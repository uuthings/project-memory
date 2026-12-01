#!/usr/bin/env python3
"""Check a project's memory directory against the project-memory 2.x layout.

Read-only: it never changes a file. It checks structure, Git exclusion, likely
secrets and size. It cannot tell whether the recorded facts are true.

Usage: python3 check_memory.py [PATH ...]

PATH is a memory directory, or a project that contains memory/ (default: the
current directory). With one path it prints every finding and a RESULT line.
With several paths, such as ~/code/*/, it prints one status line for each
project that has memory and a total; folders without memory are only counted.

Exit status: 0 when there are no errors, 1 when there are errors, 2 when no
path holds a memory directory.
"""
from pathlib import Path
from urllib.parse import unquote
import re
import subprocess
import sys

INDEX = 'MEMORY.md'
TYPES = ('rule', 'project', 'decision', 'pitfall', 'reference')
CONVENTION = re.compile(r'project-memory\s+2\.\d+-local')
STATE = re.compile(r'^now(?:-.+)?\.md$')
V1_NAMES = {'rules.md', 'project.md', 'history.md', 'deployment.md', 'git.md'}
V1_WORK = re.compile(r'^work-.+\.md$')
INDEX_LINE = re.compile(r'^\s*[-*+]\s+(?:\*\*|__|\*|_)?\[([^\]]*)\]\(([^)\s]+)[^)]*\)(.*)$')
HEADING = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
LINK = re.compile(r'\[[^\]]*\]\(([^)\s]+)[^)]*\)')
FENCE = re.compile(r'^\s*(`{3,}|~{3,})')
CODE_SPAN = re.compile(r'(`+)(.+?)\1')
PLACEHOLDER = re.compile(r'\{\{[^{}]*\}\}')
KEBAB = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
# In an unquoted YAML value these start a mapping or a comment.
YAML_BREAK = re.compile(r':(?:\s|$)|\s#')
YAML_LEAD = '[]{}>|*&!%@`#,"\''
# Hyphen, colon, full-width colon, en dash and em dash may separate a link from its summary.
SEPARATORS = ' \t*_-:' + chr(0xFF1A) + chr(0x2013) + chr(0x2014)
FULL_STOPS = '.' + chr(0x3002)
# Characters that are invisible in an editor and usually arrive by accident:
# control characters, zero-width space, word joiner, a byte-order mark inside
# the text, and bidirectional overrides.
INVISIBLE = re.compile(
    '[\x00-\x08\x0b\x0c\x0e-\x1f\x7f' + chr(0x200B) + chr(0x2060) + chr(0xFEFF)
    + chr(0x202A) + '-' + chr(0x202E) + ']'
)
SECRETS = (
    ('private key', re.compile(r'-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')),
    ('GitHub token', re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b')),
    ('API key', re.compile(r'\bsk-(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{32,}\b')),
    ('AWS access key', re.compile(r'\b(?:AKIA|ASIA)[0-9A-Z]{16}\b')),
    ('Slack token', re.compile(r'\bxox[abprs]-[A-Za-z0-9-]{10,}\b')),
    ('Google API key', re.compile(r'\bAIza[0-9A-Za-z_-]{35}\b')),
)
# (lines, bytes) above which a file is well past its target and worth tidying.
LIMIT_INDEX = (200, 25_000)
LIMIT_STATE = (60, 12_000)
LIMIT_ENTRY = (100, 20_000)
LIMIT_INDEX_LINE = 300
LIMIT_LINE = 600


class Report:
    def __init__(self, memory):
        self.memory = memory
        self.layout = 'unknown'
        self.errors = []
        self.warnings = []
        self.notes = []
        self.entries = {}
        self.reading = {}

    def error(self, text):
        self.errors.append(text)

    def warn(self, text):
        self.warnings.append(text)

    def note(self, text):
        self.notes.append(text)


def find_memory(path):
    """Return the memory directory for PATH, or None."""
    path = Path(path)
    if not path.is_dir():
        return None
    if (path / INDEX).is_file():
        return path
    if (path / 'memory').is_dir():
        return path / 'memory'
    if (path / 'rules.md').is_file() or (path / 'now.md').is_file() or (path / 'archive' / 'v1').is_dir():
        return path
    return None


def read_text(path):
    try:
        return path.read_bytes().decode('utf-8-sig').replace('\r\n', '\n')
    except (OSError, UnicodeDecodeError):
        return None


def strip_code(text):
    """Blank out fenced blocks and inline code so examples are not read as content."""
    out = []
    fence = None
    for line in text.split('\n'):
        match = FENCE.match(line)
        if fence:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
            out.append('')
        elif match:
            fence = match.group(1)
            out.append('')
        else:
            out.append(CODE_SPAN.sub(lambda m: ' ' * len(m.group(0)), line))
    return '\n'.join(out)


def local_target(link):
    """Return a link's local path, or None for URLs, anchors and mail links."""
    if '://' in link or link.startswith(('#', 'mailto:')):
        return None
    target = unquote(link.split('#', 1)[0])
    if target.startswith('./'):
        target = target[2:]
    return target or None


def same_sentence(text):
    """Reduce a summary to what matters when two copies of it are compared."""
    text = text.strip().strip(SEPARATORS).replace('\\"', '"').strip('"\'')
    return ' '.join(text.split()).rstrip(FULL_STOPS)


def yaml_unsafe(value):
    """True when a frontmatter value would not survive a strict YAML reader."""
    if len(value) > 1 and value[0] == value[-1] == '"':
        return bool(re.search(r'(?<!\\)"', value[1:-1]))
    if len(value) > 1 and value[0] == value[-1] == "'":
        return "'" in value[1:-1].replace("''", '')
    return bool(value) and (value[0] in YAML_LEAD or bool(YAML_BREAK.search(value)))


def parse_frontmatter(text):
    """Return (fields, body) or (None, text) when the file has no frontmatter.

    The body keeps blank lines in place of the frontmatter, so its line numbers
    are those of the file. The raw description is kept under 'description:raw'.
    """
    lines = text.split('\n')
    if not lines or lines[0].strip() != '---':
        return None, text
    for number in range(1, min(len(lines), 40)):
        if lines[number].strip() == '---':
            fields = {}
            for line in lines[1:number]:
                key, sep, value = line.partition(':')
                if sep and key.strip() and not key.startswith((' ', '\t', '#')):
                    value = value.strip()
                    if key.strip() == 'description':
                        fields['description:raw'] = value
                    if len(value) > 1 and value[0] == value[-1] and value[0] in '"\'':
                        value = value[1:-1].replace('\\"', '"')
                    fields[key.strip()] = value
            return fields, '\n' * (number + 1) + '\n'.join(lines[number + 1:])
    return None, text


def check_text(rep, name, text, limit, what):
    """Size and stray characters of one live file."""
    lines = text.count('\n') + (0 if text.endswith('\n') or not text else 1)
    size = len(text.encode('utf-8'))
    if lines > limit[0] or size > limit[1]:
        rep.warn(f'{name}: {lines} lines, {size:,} bytes; {what}')
    for number, line in enumerate(text.split('\n'), 1):
        if len(line) > LIMIT_LINE:
            rep.warn(f'{name}:{number}: a {len(line)}-character line; break it into short lines')
    stray = INVISIBLE.search(text)
    if stray:
        number = text.count('\n', 0, stray.start()) + 1
        rep.warn(f'{name}:{number}: invisible character U+{ord(stray.group(0)):04X}; retype the line')


def check_links(rep, name, plain, skip=()):
    for number, line in enumerate(plain.split('\n'), 1):
        for link in LINK.findall(line):
            target = local_target(link)
            if target and target not in skip and not (rep.memory / target).exists():
                rep.warn(f'{name}:{number}: link target not found: {target}')


def check_layout(rep):
    """Check the 2.x structure. Returns False when the directory is not 2.x memory."""
    mem = rep.memory
    if not (mem / INDEX).is_file():
        if (mem / 'archive' / 'v1').is_dir():
            rep.layout = 'upgrade not finished'
            rep.error('archive/v1/ exists but MEMORY.md does not: an upgrade was started and not finished')
        elif (mem / 'rules.md').is_file():
            rep.layout = '1.x'
            rep.error('rules.md is present and MEMORY.md is not: this is 1.x memory that has not been upgraded')
        else:
            rep.error('MEMORY.md is missing')
        return False

    index_text = read_text(mem / INDEX)
    if index_text is None:
        rep.error('MEMORY.md is not readable UTF-8 text')
        return False
    head = '\n'.join(index_text.split('\n')[:30])
    found = CONVENTION.search(head)
    if found:
        rep.layout = ' '.join(found.group(0).split())
    else:
        rep.layout = '2.x (convention not named)'
        rep.error("MEMORY.md does not name the convention near its top (expected 'project-memory 2.0-local')")
    rep.reading[INDEX] = len(index_text)
    check_text(rep, INDEX, index_text, LIMIT_INDEX, 'merge or prune entries and shorten lines')

    # Index lines: a list item that starts with a link. Code is blanked first,
    # so an example line inside backticks is not an index line.
    index_plain = strip_code(index_text)
    listed = {}
    summaries = {}
    sections = []
    index_targets = set()
    for number, (raw, line) in enumerate(zip(index_text.split('\n'), index_plain.split('\n')), 1):
        if PLACEHOLDER.search(line):
            rep.error(f'MEMORY.md:{number}: template text was not filled in')
        heading = HEADING.match(line)
        if heading:
            if len(heading.group(1)) == 2:
                sections.append((heading.group(2), []))
            continue
        match = INDEX_LINE.match(line)
        if not match:
            continue
        target = local_target(match.group(2))
        if target is None:
            continue
        index_targets.add(target)
        if not (mem / target).is_file():
            rep.error(f'MEMORY.md:{number}: index line points at a missing file: {target}')
            continue
        summary = same_sentence(INDEX_LINE.match(raw).group(3))
        if not summary:
            rep.warn(f'MEMORY.md:{number}: index line has no summary: {target}')
        if len(raw) > LIMIT_INDEX_LINE:
            rep.warn(f'MEMORY.md:{number}: a {len(raw)}-character index line; keep it to one sentence')
        if '/' not in target and target.endswith('.md'):
            listed.setdefault(target, []).append(number)
            summaries.setdefault(target, summary)
            if sections:
                sections[-1][1].append(target)
    check_links(rep, INDEX, index_plain, skip=index_targets)

    # Top-level files and folders.
    entry_files = []
    state_files = []
    for path in sorted(mem.iterdir(), key=lambda p: p.name):
        name = path.name
        if path.is_dir():
            if name == 'archive':
                continue
            if name == '.recovery':
                rep.error('.recovery/ is left over from the 1.x layout: keep what is needed under archive/ and delete the rest')
            elif name == '.git':
                rep.warn('memory has its own .git: do not keep a separate repository inside memory')
            elif not name.startswith('.'):
                rep.warn(f'unexpected folder: {name}/ (entries live at the top level; frozen records go under archive/)')
            continue
        if name == INDEX or name.startswith('.'):
            continue
        if not name.endswith('.md'):
            rep.warn(f'unexpected file: {name}')
        elif STATE.match(name):
            state_files.append(path)
        else:
            entry_files.append(path)

    # State files.
    if not (mem / 'now.md').is_file():
        rep.error('now.md is missing')
    for path in state_files:
        text = read_text(path)
        if text is None:
            rep.error(f'{path.name} is not readable UTF-8 text')
            continue
        if path.name == 'now.md':
            rep.reading['now.md'] = len(text)
        if not text.strip():
            rep.error(f'{path.name} is empty')
            continue
        plain = strip_code(text)
        for number, line in enumerate(plain.split('\n'), 1):
            if PLACEHOLDER.search(line):
                rep.error(f'{path.name}:{number}: template text was not filled in')
        check_text(rep, path.name, text, LIMIT_STATE, 'it should hold only the present state and next steps')
        check_links(rep, path.name, plain)

    # Entries.
    for path in entry_files:
        name = path.name
        text = read_text(path)
        if text is None:
            rep.error(f'{name} is not readable UTF-8 text')
            continue
        fields, body = parse_frontmatter(text)
        if fields is None:
            if name in V1_NAMES or V1_WORK.match(name):
                rep.error(f'{name} is left over from the 1.x layout: move it to archive/v1/ or rewrite it as entries')
            else:
                rep.error(f'{name} has no frontmatter (name, description, type, updated)')
            continue
        stem = name[:-3]
        if fields.get('name') != stem:
            rep.error(f"{name}: frontmatter name must be '{stem}'")
        kind = fields.get('type', '')
        if kind in TYPES:
            rep.entries[stem] = kind
        else:
            rep.error(f"{name}: frontmatter type must be one of {', '.join(TYPES)}")
        description = fields.get('description', '')
        if not description:
            rep.error(f'{name}: frontmatter description is empty')
        elif yaml_unsafe(fields.get('description:raw', '')):
            rep.warn(f'{name}: put the description in double quotes; as written, a strict YAML reader rejects it')
        if any(PLACEHOLDER.search(value) for value in fields.values()):
            rep.error(f'{name}: template text was not filled in (frontmatter)')
        if not DATE.match(fields.get('updated', '')):
            rep.warn(f'{name}: frontmatter updated should be a date such as 2026-01-31')
        if not KEBAB.match(stem):
            rep.warn(f'{name}: use a short lowercase name with hyphens')
        if not body.strip():
            rep.warn(f'{name}: the entry has no content')
        plain = strip_code(body)
        if PLACEHOLDER.search(plain):
            rep.warn(f'{name}: the body still contains template text')
        check_text(rep, name, text, LIMIT_ENTRY, 'split it into one entry per topic')
        check_links(rep, name, plain)
        lines = listed.get(name)
        if not lines:
            rep.error(f'{name} is not listed in MEMORY.md: list it, or merge it into the entry that covers its topic')
            continue
        if len(lines) > 1:
            rep.warn(f"{name} is listed {len(lines)} times in MEMORY.md (lines {', '.join(map(str, lines))})")
        if description and summaries.get(name) and summaries[name] != same_sentence(description):
            rep.warn(f'MEMORY.md:{lines[0]}: the index line differs from the description in {name}')
    if not entry_files:
        rep.warn('there are no entries yet')

    # A section of the index holds entries of one type.
    for title, targets in sections:
        kinds = [(target, rep.entries.get(target[:-3])) for target in targets]
        kinds = [(target, kind) for target, kind in kinds if kind]
        if len({kind for _, kind in kinds}) > 1:
            shown = ', '.join(f'{target} ({kind})' for target, kind in kinds)
            rep.warn(f"MEMORY.md: section '{title}' mixes entry types: {shown}")
    return True


def run_git(args, cwd):
    try:
        done = subprocess.run(['git'] + args, cwd=str(cwd), capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None, ''
    return done.returncode, done.stdout.decode('utf-8', 'replace')


def check_git(rep):
    mem = rep.memory
    parent = mem.parent
    code, _ = run_git(['rev-parse', '--show-toplevel'], parent)
    if code is None:
        rep.note('git is not available: tracking was not checked')
        return
    if code != 0:
        rep.note('not inside a Git work tree: tracking was not checked')
        return
    code, out = run_git(['ls-files', '-z', '--', mem.name], parent)
    tracked = [name for name in out.split('\0') if name]
    if tracked:
        shown = ', '.join(tracked[:3]) + (', ...' if len(tracked) > 3 else '')
        rep.error(f'Git tracks {len(tracked)} file(s) in memory ({shown}): memory must never be committed')
    code, _ = run_git(['check-ignore', '-q', '--no-index', '--', mem.name], parent)
    if code == 1:
        rep.error(f'Git does not ignore {mem.name}/: add it to the file named by `git rev-parse --git-path info/exclude`')
    elif code != 0:
        rep.note('could not read the Git ignore rules for memory')


def check_secrets(rep):
    for path in sorted(rep.memory.rglob('*')):
        rel = path.relative_to(rep.memory)
        if rel.parts[0] == '.git' or not path.is_file() or path.is_symlink():
            continue
        try:
            if path.stat().st_size > 2_000_000:
                continue
        except OSError:
            continue
        text = read_text(path)
        if text is None:
            continue
        frozen = rel.parts[0] in ('archive', '.recovery')
        for label, pattern in SECRETS:
            for match in pattern.finditer(text):
                line = text.count('\n', 0, match.start()) + 1
                message = f'{rel.as_posix()}:{line}: looks like a {label} (value not shown)'
                if frozen:
                    rep.warn(message + '; it is in a frozen copy, so tell the user')
                else:
                    rep.error(message + '; record where the credential is kept, not its value')


def check(path):
    """Check the memory at PATH and return a Report, or None when there is no memory."""
    memory = find_memory(path)
    if memory is None:
        return None
    rep = Report(memory.resolve())
    if memory.is_symlink():
        rep.note('memory is a symbolic link: the checks ran on the folder it points to')
    check_layout(rep)
    check_git(rep)
    check_secrets(rep)
    return rep


def status(rep):
    """One short phrase for a report, as used when several paths are checked."""
    if rep is None:
        return 'no memory'
    if rep.layout == '1.x':
        return '1.x, not upgraded'
    if rep.layout == 'upgrade not finished':
        return 'upgrade not finished'
    if rep.errors:
        return f'FAILED, {len(rep.errors)} error(s)'
    if rep.warnings:
        return f'OK, {len(rep.warnings)} warning(s)'
    return 'OK'


def check_many(targets):
    """One status line per project with memory, then a total. Returns the exit status."""
    tally = {}
    missing = 0
    for target in targets:
        rep = check(target)
        if rep is None:
            missing += 1
            continue
        if rep.layout in ('1.x', 'upgrade not finished'):
            group = 'not upgraded' if rep.layout == '1.x' else 'upgrade not finished'
        else:
            group = 'failed' if rep.errors else 'OK'
        tally[group] = tally.get(group, 0) + 1
        print(f'{status(rep):<22} {target}')
    found = sum(tally.values())
    parts = [f'{group} {tally[group]}' for group in ('OK', 'not upgraded', 'upgrade not finished', 'failed') if tally.get(group)]
    line = f"Total: {found} with memory ({', '.join(parts)})" if found else 'Total: no memory found'
    if missing:
        line += f'; {missing} folder(s) without memory not listed'
    print(line)
    if not found:
        return 2
    return 0 if tally.get('OK', 0) == found else 1


def render(rep):
    lines = [f'Memory: {rep.memory}', f'Layout: {rep.layout}']
    lines += [f'ERROR  {text}' for text in rep.errors]
    lines += [f'WARN   {text}' for text in rep.warnings]
    lines += [f'NOTE   {text}' for text in rep.notes]
    if rep.entries:
        counts = ', '.join(f'{kind} {sum(1 for k in rep.entries.values() if k == kind)}' for kind in TYPES)
        lines.append(f'Entries: {len(rep.entries)} ({counts})')
    if rep.reading:
        parts = ' + '.join(f'{name} {size:,}' for name, size in rep.reading.items())
        lines.append(f'Read at the start of a session: {parts} = {sum(rep.reading.values()):,} characters')
    if rep.errors:
        lines.append(f'RESULT: FAILED, {len(rep.errors)} error(s) and {len(rep.warnings)} warning(s)')
    elif rep.warnings:
        lines.append(f'RESULT: OK, with {len(rep.warnings)} warning(s) to review')
    else:
        lines.append('RESULT: OK')
    return '\n'.join(lines)


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    if any(arg in ('-h', '--help') for arg in args):
        print(__doc__.strip())
        return 0
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors='replace')
        except (AttributeError, ValueError):
            pass
    if len(args) > 1:
        return check_many(args)
    target = args[0] if args else '.'
    rep = check(target)
    if rep is None:
        print(f'No memory directory found at {target} (expected MEMORY.md there or in memory/).', file=sys.stderr)
        return 2
    print(render(rep))
    return 1 if rep.errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
