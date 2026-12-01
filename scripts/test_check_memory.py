#!/usr/bin/env python3
"""Tests for check_memory.py. Every fixture is synthetic and built in a temporary folder."""
from pathlib import Path
from unittest import mock
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True  # keep the package folder free of caches

import check_memory  # noqa: E402

HEADER = (
    '# Project memory\n\n'
    'Convention: project-memory 2.0-local. Project: Sample. This directory stays on this machine.\n\n'
    '- **Start of a session:** read this file and [now.md](now.md).\n'
    '- **Recording:** add `<short-kebab-name>.md` and one line here.\n\n'
)
NOW = '# Now\n\nChecked 2026-01-31 against main.\n\n## Next\n\nShip the sample.\n'


ENTRIES = {
    'commit-rules': 'rule',
    'overview': 'project',
    'sample-layout': 'decision',
    'release-process': 'reference',
}
DESCRIPTIONS = {
    'commit-rules': 'Write commit messages in English, one change per commit.',
    'overview': 'What the sample is and where its parts live.',
    'sample-layout': 'Use the sample layout, because it is easy to test.',
    'release-process': 'How a release is built and checked.',
}


def entry(name, kind='decision', description=None, updated='2026-01-31', body='The fact.\n'):
    if description is None:
        description = DESCRIPTIONS.get(name, 'A summary.')
    return f'---\nname: {name}\ndescription: {description}\ntype: {kind}\nupdated: {updated}\n---\n\n{body}'


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def make_valid(root):
    """A small, correct 2.x memory under root/memory."""
    mem = root / 'memory'
    index = (
        '## Must follow\n\n'
        '- [commit-rules](commit-rules.md) — Write commit messages in English, one change per commit.\n\n'
        '## Project\n\n'
        '- [overview](overview.md) — What the sample is and where its parts live.\n\n'
        '## Decisions\n\n'
        '- [sample-layout](sample-layout.md) — Use the sample layout, because it is easy to test.\n\n'
        '## Pitfalls\n\nNone yet.\n\n'
        '## References\n\n'
        '- [release-process](release-process.md) — How a release is built and checked.\n'
    )
    write(mem / 'MEMORY.md', HEADER + index)
    write(mem / 'now.md', NOW)
    for name, kind in ENTRIES.items():
        write(mem / f'{name}.md', entry(name, kind))
    return mem


def make_v1(root):
    mem = root / 'memory'
    write(mem / 'rules.md', '# Rules\n\nConvention: project-memory 1.2-local.\n')
    write(mem / 'project.md', '# Project\n')
    write(mem / 'now.md', '# Now\n')
    write(mem / 'history.md', '# History\n')
    write(mem / '.recovery' / 'now.md.20260101T000000.a1', '# Now\n')
    return mem


class Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def assertHas(self, items, fragment):
        self.assertTrue(any(fragment in item for item in items), f'{fragment!r} not in {items!r}')

    def assertClean(self, rep):
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])


class LayoutTests(Case):
    def test_valid_memory_passes(self):
        mem = make_valid(self.root)
        rep = check_memory.check(mem)
        self.assertClean(rep)
        self.assertEqual(rep.layout, 'project-memory 2.0-local')
        self.assertEqual(sorted(rep.entries.values()), ['decision', 'project', 'reference', 'rule'])
        self.assertEqual(set(rep.reading), {'MEMORY.md', 'now.md'})
        self.assertTrue(check_memory.render(rep).endswith('RESULT: OK'))

    def test_project_root_is_accepted(self):
        make_valid(self.root)
        rep = check_memory.check(self.root)
        self.assertClean(rep)
        self.assertEqual(rep.memory.name, 'memory')

    def test_no_memory(self):
        self.assertIsNone(check_memory.check(self.root))
        self.assertIsNone(check_memory.check(self.root / 'absent'))

    def test_v1_memory_is_reported_as_not_upgraded(self):
        mem = make_v1(self.root)
        rep = check_memory.check(mem)
        self.assertEqual(rep.layout, '1.x')
        self.assertHas(rep.errors, 'has not been upgraded')
        self.assertEqual(len(rep.errors), 1)

    def test_unfinished_upgrade(self):
        mem = self.root / 'memory'
        write(mem / 'archive' / 'v1' / 'rules.md', '# Rules\n')
        rep = check_memory.check(self.root)
        self.assertHas(rep.errors, 'started and not finished')

    def test_convention_must_be_named(self):
        mem = make_valid(self.root)
        text = (mem / 'MEMORY.md').read_text(encoding='utf-8')
        write(mem / 'MEMORY.md', text.replace('project-memory 2.0-local', 'our own layout'))
        self.assertHas(check_memory.check(mem).errors, 'does not name the convention')

    def test_later_2x_conventions_are_accepted(self):
        mem = make_valid(self.root)
        text = (mem / 'MEMORY.md').read_text(encoding='utf-8')
        write(mem / 'MEMORY.md', text.replace('2.0-local', '2.3-local'))
        rep = check_memory.check(mem)
        self.assertClean(rep)
        self.assertEqual(rep.layout, 'project-memory 2.3-local')

    def test_now_is_required(self):
        mem = make_valid(self.root)
        (mem / 'now.md').unlink()
        # The header links to now.md, so the missing file is also a broken link.
        rep = check_memory.check(mem)
        self.assertHas(rep.errors, 'now.md is missing')
        write(mem / 'now.md', '  \n')
        self.assertHas(check_memory.check(mem).errors, 'now.md is empty')

    def test_state_files_for_parallel_work_are_not_entries(self):
        mem = make_valid(self.root)
        write(mem / 'now-payments.md', NOW)
        write(mem / 'now.md', NOW + '\n- [payments](now-payments.md): checkout rework\n')
        self.assertClean(check_memory.check(mem))


class IndexTests(Case):
    def test_entry_missing_from_index(self):
        mem = make_valid(self.root)
        write(mem / 'forgotten.md', entry('forgotten', 'pitfall'))
        self.assertHas(check_memory.check(mem).errors, 'forgotten.md is not listed in MEMORY.md')

    def test_index_line_without_file(self):
        mem = make_valid(self.root)
        (mem / 'overview.md').unlink()
        self.assertHas(check_memory.check(mem).errors, 'index line points at a missing file: overview.md')

    def test_duplicate_and_empty_index_lines(self):
        mem = make_valid(self.root)
        with (mem / 'MEMORY.md').open('a', encoding='utf-8') as handle:
            handle.write('- [overview](overview.md) — Listed again.\n- [sample-layout](sample-layout.md)\n')
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'overview.md is listed 2 times')
        self.assertHas(rep.warnings, 'index line has no summary: sample-layout.md')

    def test_index_line_repeats_the_description(self):
        mem = make_valid(self.root)
        text = (mem / 'MEMORY.md').read_text(encoding='utf-8')
        write(mem / 'MEMORY.md', text.replace('What the sample is and where its parts live.', 'About the sample.'))
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertEqual(len(rep.warnings), 1)
        self.assertHas(rep.warnings, 'the index line differs from the description in overview.md')

    def test_quoting_and_final_stop_do_not_count_as_a_difference(self):
        mem = make_valid(self.root)
        quoted = '"Use the sample layout, because it is easy to test"'
        write(mem / 'sample-layout.md', entry('sample-layout', 'decision', description=quoted))
        self.assertClean(check_memory.check(mem))

    def test_section_with_mixed_types(self):
        mem = make_valid(self.root)
        write(mem / 'overview.md', entry('overview', 'pitfall'))
        write(mem / 'area-notes.md', entry('area-notes', 'project', description='Notes on one area.'))
        text = (mem / 'MEMORY.md').read_text(encoding='utf-8')
        write(mem / 'MEMORY.md', text.replace('## Decisions', '- [area-notes](area-notes.md) — Notes on one area.\n\n## Decisions'))
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, "section 'Project' mixes entry types: overview.md (pitfall), area-notes.md (project)")

    def test_emphasised_index_links_count(self):
        mem = make_valid(self.root)
        text = (mem / 'MEMORY.md').read_text(encoding='utf-8')
        write(mem / 'MEMORY.md', text.replace('- [overview](overview.md)', '- **[overview](overview.md)**'))
        self.assertClean(check_memory.check(mem))

    def test_index_may_point_straight_at_a_tracked_document(self):
        mem = make_valid(self.root)
        write(self.root / 'docs' / 'decisions.md', '# Decisions\n')
        with (mem / 'MEMORY.md').open('a', encoding='utf-8') as handle:
            handle.write('- [Decision log](../docs/decisions.md) — Numbered decisions.\n')
        self.assertClean(check_memory.check(mem))
        (self.root / 'docs' / 'decisions.md').unlink()
        self.assertHas(check_memory.check(mem).errors, 'points at a missing file: ../docs/decisions.md')

    def test_links_in_code_are_examples(self):
        mem = make_valid(self.root)
        body = 'Link entries as `[other](other.md)`.\n\n```\n[block](block.md) {{placeholder}}\n```\n'
        write(mem / 'overview.md', entry('overview', 'project', body=body))
        self.assertClean(check_memory.check(mem))

    def test_broken_link_in_an_entry_is_a_warning(self):
        mem = make_valid(self.root)
        write(mem / 'overview.md', entry('overview', 'project', body='See [the guide](../docs/guide.md).\n'))
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'overview.md:8: link target not found: ../docs/guide.md')


class EntryTests(Case):
    def test_frontmatter_problems(self):
        mem = make_valid(self.root)
        write(mem / 'overview.md', 'Just text.\n')
        write(mem / 'sample-layout.md', entry('another-name', 'decision'))
        write(mem / 'release-process.md', entry('release-process', 'guide'))
        write(mem / 'commit-rules.md', entry('commit-rules', 'rule', description=''))
        errors = check_memory.check(mem).errors
        self.assertHas(errors, 'overview.md has no frontmatter')
        self.assertHas(errors, "sample-layout.md: frontmatter name must be 'sample-layout'")
        self.assertHas(errors, 'release-process.md: frontmatter type must be one of')
        self.assertHas(errors, 'commit-rules.md: frontmatter description is empty')

    def test_entry_warnings(self):
        mem = make_valid(self.root)
        write(mem / 'overview.md', entry('overview', 'project', updated='last week', body=''))
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'overview.md: frontmatter updated should be a date')
        self.assertHas(rep.warnings, 'overview.md: the entry has no content')

    def test_description_that_strict_yaml_rejects(self):
        mem = make_valid(self.root)
        cases = {
            'overview': 'Layout: what lives where.',
            'sample-layout': '`sample` is the layout to use.',
            'release-process': '"Build, then "check" the release."',
        }
        text = (mem / 'MEMORY.md').read_text(encoding='utf-8')
        for name, description in cases.items():
            write(mem / f'{name}.md', entry(name, ENTRIES[name], description=description))
            text = text.replace(DESCRIPTIONS[name], description.strip('"'))
        write(mem / 'MEMORY.md', text)
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertEqual(len(rep.warnings), 3)
        for name in cases:
            self.assertHas(rep.warnings, f'{name}.md: put the description in double quotes')

    def test_quoted_description_is_accepted(self):
        mem = make_valid(self.root)
        description = 'Layout: what lives where, and "why".'
        quoted = '"' + description.replace('"', '\\"') + '"'
        write(mem / 'overview.md', entry('overview', 'project', description=quoted))
        text = (mem / 'MEMORY.md').read_text(encoding='utf-8')
        write(mem / 'MEMORY.md', text.replace(DESCRIPTIONS['overview'], description))
        self.assertClean(check_memory.check(mem))

    def test_file_name_style(self):
        mem = make_valid(self.root)
        write(mem / 'Release_Notes.md', entry('Release_Notes', 'reference', description='Where notes are kept.'))
        with (mem / 'MEMORY.md').open('a', encoding='utf-8') as handle:
            handle.write('- [Release_Notes](Release_Notes.md) — Where notes are kept.\n')
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'Release_Notes.md: use a short lowercase name with hyphens')

    def test_template_text_left_in_place(self):
        mem = make_valid(self.root)
        write(mem / 'now.md', '# Now\n\n{{The current goal.}}\n')
        write(mem / 'overview.md', entry('overview', 'project', description='{{One line.}}'))
        with (mem / 'MEMORY.md').open('a', encoding='utf-8') as handle:
            handle.write('\n{{`pitfall` entries: what went wrong.}}\n')
        errors = check_memory.check(mem).errors
        self.assertHas(errors, 'now.md:3: template text was not filled in')
        self.assertHas(errors, 'overview.md: template text was not filled in')
        self.assertHas(errors, 'MEMORY.md:')

    def test_leftovers_from_v1(self):
        mem = make_valid(self.root)
        write(mem / 'history.md', '# History\n')
        write(mem / 'work-payments.md', '# Work\n')
        write(mem / '.recovery' / 'now.md.20260101T000000.a1', '# Now\n')
        errors = check_memory.check(mem).errors
        self.assertHas(errors, 'history.md is left over from the 1.x layout')
        self.assertHas(errors, 'work-payments.md is left over from the 1.x layout')
        self.assertHas(errors, '.recovery/ is left over from the 1.x layout')

    def test_archive_is_not_checked_as_entries(self):
        mem = make_valid(self.root)
        write(mem / 'archive' / 'v1' / 'rules.md', '# Rules\n')
        write(mem / 'archive' / 'v1' / 'recovery' / 'work-a.md.exit', '# Work\n')
        self.assertClean(check_memory.check(mem))

    def test_unexpected_items(self):
        mem = make_valid(self.root)
        write(mem / 'notes.txt', 'text\n')
        write(mem / 'drafts' / 'idea.md', 'text\n')
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'unexpected file: notes.txt')
        self.assertHas(rep.warnings, 'unexpected folder: drafts/')

    def test_size_warnings(self):
        mem = make_valid(self.root)
        write(mem / 'now.md', NOW + 'line\n' * 80)
        write(mem / 'overview.md', entry('overview', 'project', body='word ' * 200 + '\n'))
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'now.md: 87 lines')
        self.assertHas(rep.warnings, 'overview.md:8: a 1000-character line')

    def test_invisible_characters(self):
        mem = make_valid(self.root)
        write(mem / 'overview.md', entry('overview', 'project', body='A zero-width' + chr(0x200B) + ' space.\n'))
        write(mem / 'now.md', NOW + 'A stray mark' + chr(0xFEFF) + ' here.\n')
        rep = check_memory.check(mem)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'overview.md:8: invisible character U+200B')
        self.assertHas(rep.warnings, 'now.md:8: invisible character U+FEFF')

    def test_byte_order_mark_at_the_start_is_accepted(self):
        mem = make_valid(self.root)
        raw = (mem / 'overview.md').read_bytes()
        (mem / 'overview.md').write_bytes(b'\xef\xbb\xbf' + raw)
        self.assertClean(check_memory.check(mem))

    def test_other_languages(self):
        mem = self.root / 'memory'
        index = (
            '# 项目记忆\n\n约定：project-memory 2.0-local。项目：示例。本目录只留在本机。\n\n'
            '- **开工：**先读本文件和 [now.md](now.md)。\n\n'
            '## 必须遵守\n\n- [提交规范](commit-rules.md) — 提交信息用英文，一次提交只做一件事。\n\n'
            '## 决定\n\n- [示例结构](sample-layout.md)：采用示例结构，便于测试。\n'
        )
        rule = '提交信息用英文，一次提交只做一件事。'
        choice = '采用示例结构，便于测试。'
        write(mem / 'MEMORY.md', index)
        write(mem / 'now.md', '# 当前状态\n\n下一步：发布示例。\n')
        write(mem / 'commit-rules.md', entry('commit-rules', 'rule', description=rule, body='原因：便于检索。\n'))
        write(mem / 'sample-layout.md', entry('sample-layout', 'decision', description=choice, body='原因：便于测试。\n'))
        self.assertClean(check_memory.check(mem))


class TemplateTests(Case):
    def test_filled_templates_pass(self):
        mem = self.root / 'memory'
        index = (ROOT / 'assets' / 'memory' / 'MEMORY.md').read_text(encoding='utf-8')
        index = index.replace('{{project_name}}', 'Sample')
        index = re.sub(r'\{\{`decision` entries[^{}]*\}\}', '- [sample-layout](sample-layout.md) — Use the sample layout.', index)
        self.assertIn('- [sample-layout]', index)
        index = re.sub(r'\{\{[^{}]*\}\}', 'None yet.', index)
        now = re.sub(r'\{\{[^{}]*\}\}', 'Nothing.', (ROOT / 'assets' / 'memory' / 'now.md').read_text(encoding='utf-8'))
        item = (ROOT / 'assets' / 'memory' / 'entry.md').read_text(encoding='utf-8')
        item = item.replace('{{short-kebab-name}}', 'sample-layout').replace('{{rule | project | decision | pitfall | reference}}', 'decision')
        item = item.replace('{{YYYY-MM-DD}}', '2026-01-31')
        item = re.sub(r'(?m)^description: \{\{[^{}]*\}\}$', 'description: Use the sample layout.', item)
        item = re.sub(r'\{\{[^{}]*\}\}', 'Filled in.', item)
        write(mem / 'MEMORY.md', index)
        write(mem / 'now.md', now)
        write(mem / 'sample-layout.md', item)
        self.assertClean(check_memory.check(mem))

    def test_chinese_index_template_passes(self):
        mem = self.root / 'memory'
        index = (ROOT / 'assets' / 'memory' / 'MEMORY.zh-CN.md').read_text(encoding='utf-8')
        english = (ROOT / 'assets' / 'memory' / 'MEMORY.md').read_text(encoding='utf-8')
        self.assertEqual(index.count('\n## '), english.count('\n## '))
        self.assertEqual(index.count('\n- **'), english.count('\n- **'))
        index = index.replace('{{project_name}}', 'Sample')
        line = '- [sample-layout](sample-layout.md) — 采用示例结构，便于测试。'
        index = re.sub(r'\{\{`decision` 条目[^{}]*\}\}', line, index)
        self.assertIn(line, index)
        index = re.sub(r'\{\{[^{}]*\}\}', '暂无。', index)
        write(mem / 'MEMORY.md', index)
        write(mem / 'now.md', '# 现状\n\n下一步：发布示例。\n')
        write(mem / 'sample-layout.md', entry('sample-layout', 'decision', description='采用示例结构，便于测试。'))
        self.assertClean(check_memory.check(mem))

    def test_raw_templates_fail(self):
        mem = self.root / 'memory'
        shutil.copytree(ROOT / 'assets' / 'memory', mem)
        (mem / 'entry.md').rename(mem / 'sample-layout.md')
        errors = check_memory.check(mem).errors
        self.assertHas(errors, 'template text was not filled in')
        self.assertHas(errors, 'sample-layout.md is not listed in MEMORY.md')


@unittest.skipUnless(shutil.which('git'), 'git is not installed')
class GitTests(Case):
    def setUp(self):
        super().setUp()
        empty = self.root / 'empty-gitconfig'
        empty.write_text('', encoding='utf-8')
        patch = mock.patch.dict(os.environ, {'GIT_CONFIG_GLOBAL': str(empty), 'GIT_CONFIG_NOSYSTEM': '1'})
        patch.start()
        self.addCleanup(patch.stop)
        self.project = self.root / 'project'
        self.project.mkdir()
        self.git('init', '-q')
        self.mem = make_valid(self.project)

    def git(self, *args):
        subprocess.run(['git', *args], cwd=str(self.project), check=True, capture_output=True)

    def exclude(self, rule):
        with (self.project / '.git' / 'info' / 'exclude').open('a', encoding='utf-8') as handle:
            handle.write(rule + '\n')

    def test_ignored_and_untracked_passes(self):
        self.exclude('/memory/')
        rep = check_memory.check(self.project)
        self.assertClean(rep)
        self.assertEqual(rep.notes, [])

    def test_not_ignored(self):
        self.assertHas(check_memory.check(self.project).errors, 'Git does not ignore memory/')

    def test_tracked_files(self):
        self.exclude('/memory/')
        self.git('add', '-f', 'memory/now.md', 'memory/MEMORY.md')
        errors = check_memory.check(self.project).errors
        self.assertHas(errors, 'Git tracks 2 file(s) in memory')
        self.assertEqual(len(errors), 1)

    def test_nested_repository(self):
        self.exclude('/memory/')
        subprocess.run(['git', 'init', '-q'], cwd=str(self.mem), check=True, capture_output=True)
        rep = check_memory.check(self.project)
        self.assertEqual(rep.errors, [])
        self.assertHas(rep.warnings, 'memory has its own .git')

    def test_outside_a_repository(self):
        mem = make_valid(self.root / 'plain')
        rep = check_memory.check(mem)
        self.assertClean(rep)
        self.assertHas(rep.notes, 'not inside a Git work tree')


class SecretTests(Case):
    def test_secrets_are_reported_without_their_value(self):
        mem = make_valid(self.root)
        token = 'gh' + 'p_' + 'A1b2' * 9
        key = '-----BEGIN ' + 'OPENSSH PRIVATE KEY-----'
        write(mem / 'release-process.md', entry('release-process', 'reference', body=f'Token: {token}\n'))
        write(mem / 'archive' / 'v1' / 'history.md', f'old\n{key}\n')
        rep = check_memory.check(mem)
        self.assertHas(rep.errors, 'release-process.md:8: looks like a GitHub token')
        self.assertHas(rep.warnings, 'archive/v1/history.md:2: looks like a private key')
        self.assertNotIn(token, check_memory.render(rep))

    def test_ordinary_words_are_not_secrets(self):
        mem = make_valid(self.root)
        name = 'sk' + '-learn-pipeline-configuration-notes'  # long, but an ordinary hyphenated name
        body = f'The task-runner reads {name} and risk-register.\n'
        write(mem / 'overview.md', entry('overview', 'project', body=body))
        self.assertClean(check_memory.check(mem))


class CommandTests(Case):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(HERE / 'check_memory.py'), *args], capture_output=True, text=True)

    def test_exit_codes(self):
        mem = make_valid(self.root / 'good')
        done = self.run_script(str(mem))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('RESULT: OK', done.stdout)
        self.assertIn('Entries: 4 (rule 1, project 1, decision 1, pitfall 0, reference 1)', done.stdout)
        old = make_v1(self.root / 'old')
        done = self.run_script(str(old))
        self.assertEqual(done.returncode, 1)
        self.assertIn('RESULT: FAILED', done.stdout)
        self.assertEqual(self.run_script(str(self.root / 'absent')).returncode, 2)

    def test_several_paths_give_one_line_each(self):
        good = make_valid(self.root / 'good')
        make_v1(self.root / 'old')
        (self.root / 'bare').mkdir()
        broken = make_valid(self.root / 'broken')
        (broken / 'overview.md').unlink()
        done = self.run_script(str(good), str(self.root / 'old'), str(self.root / 'bare'), str(self.root / 'broken'))
        self.assertEqual(done.returncode, 1)
        lines = done.stdout.splitlines()
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith('OK '), lines[0])
        self.assertTrue(lines[1].startswith('1.x, not upgraded'), lines[1])
        self.assertTrue(lines[2].startswith('FAILED, 1 error(s)'), lines[2])
        self.assertEqual(lines[3], 'Total: 3 with memory (OK 1, not upgraded 1, failed 1); 1 folder(s) without memory not listed')
        done = self.run_script(str(good), str(self.root / 'bare'))
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout.splitlines()[-1], 'Total: 1 with memory (OK 1); 1 folder(s) without memory not listed')
        (self.root / 'bare2').mkdir()
        done = self.run_script(str(self.root / 'bare'), str(self.root / 'bare2'))
        self.assertEqual(done.returncode, 2)
        self.assertEqual(done.stdout.strip(), 'Total: no memory found; 2 folder(s) without memory not listed')

    def test_checker_changes_nothing(self):
        mem = make_valid(self.root)
        before = {p.relative_to(mem).as_posix(): p.read_bytes() for p in mem.rglob('*') if p.is_file()}
        self.run_script(str(mem))
        after = {p.relative_to(mem).as_posix(): p.read_bytes() for p in mem.rglob('*') if p.is_file()}
        self.assertEqual(before, after)


if __name__ == '__main__':
    unittest.main()
