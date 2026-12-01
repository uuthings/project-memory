---
name: project-memory
description: Set up, upgrade, tidy, and check portable local project memory for coding agents. The memory is an index, a current-state file, and one small file per topic, shared by every agent that works on the project. Use when asked to create project memory, to update, tidy, clean up, upgrade or check a project's memory, or to bring older records into this layout. Routine reading and recording follow the rules inside the project's own memory and do not need this skill. The entire generated memory directory always stays local and is never committed to Git.
---

# Project Memory

Give each project one `memory/` directory that any agent reads at the start of a session and keeps current while it works. This skill holds the procedures for setting memory up, upgrading it, tidying it and checking it. A project that already has memory stays usable without the skill, because the operating rules sit at the top of its own `MEMORY.md`.

**The entire generated memory directory stays local and is never committed to Git, in every project, including private repositories.** The reusable skill source and templates can be versioned normally.

## Layout

```text
project/
├── AGENTS.md          Entry pointer; existing project rules stay
└── memory/            Entire directory stays local
    ├── MEMORY.md      Operating rules and the index: one line per entry
    ├── now.md         Where the work stands and what comes next
    ├── <topic>.md     One entry per topic, as many as the project needs
    └── archive/       Frozen originals from an upgrade or migration; not read at startup
```

An agent reads `MEMORY.md` and `now.md` at the start of every session and opens an entry only when its index line touches the task. Entries are small and independent: a wrong edit costs one topic, so no backup copies are kept, and the index can be rebuilt from the entries' frontmatter.

| Entry type | Holds | Index section |
|---|---|---|
| `rule` | A constraint that applies to all work here and that no tracked project file states | Must follow |
| `project` | Purpose, scope, architecture, key locations, milestones | Project |
| `decision` | A confirmed requirement or decision and its reason | Decisions |
| `pitfall` | Something that went wrong or is easy to get wrong, and how to avoid it | Pitfalls |
| `reference` | Where something lives or how a repeatable procedure runs, such as deployment | References |

- **Index lines.** An entry's line in the index repeats its `description`, one sentence of at most 300 characters. The line is how an agent finds the entry, so it names what a reader would come looking for, such as an identifier, a device name or a command format the entry holds. For a `rule` entry the sentence states the rule itself and must be enough to follow it without opening the entry. Split an entry whose rules do not fit one sentence.
- **Topics.** A topic is something an agent would look up by itself: one rule, one decision, one area of the code, one procedure. Facts that are always needed together are one entry. When an item fits two types, choose by how it will be used: if breaking it would be a mistake in any task, it is a `rule`; if it matters only to work on its own subject, it is a `decision` or a `pitfall`.
- **Tracked rules stay tracked.** Rules the project already keeps in Git, such as `AGENTS.md` or a contribution guide, stay at their source. One `rule` entry names those files and when to read each.
- **Local rules.** A `rule` entry is for a constraint no tracked file states: something the user said, or a rule that reaches agents only through one tool's global instructions. It exists on this machine only, so a clone does not carry it. A rule that should bind everyone who clones the repository belongs in a tracked file: propose that to the user, and do not edit tracked rules unasked. When a local rule or a confirmed decision departs from what a tracked file says, say so in the entry's line, list the difference under what waits on the user in `now.md`, and take the note out again once the tracked file catches up.
- **No duplication.** Memory never repeats what the code, Git history or tracked documents already say. A `project` entry says where things live and how they fit together; it does not restate signatures, counts or other details a look at the code gives, because those go stale. An index line may point straight at a tracked document when a link and a sentence say all there is to say.
- **Language.** Write memory in the language the user writes to you in, unless the user or the project's rules name another. Existing memory keeps its language. Headings, labels and the rules at the top of `MEMORY.md` are translated with the rest; file names, frontmatter keys, type values and the convention identifier stay exactly as given. For Chinese, use the maintained [Chinese MEMORY.md template](assets/memory/MEMORY.zh-CN.md), so every project gets the same wording of the rules.

Generated memory records the convention identifier `project-memory 2.0-local` in the first lines of `MEMORY.md`.

## Choose the operation

- **No memory yet:** initialize when the user asks for it or is explicitly creating a new project. A missing directory during ordinary work is not permission to create one.
- **`memory/MEMORY.md` exists:** work by the rules at its top. When the user asks to update, tidy or clean up memory, run Tidy and then Check.
- **`memory/rules.md` exists without `MEMORY.md`:** this is the 1.x layout. It keeps working by its own rules. When the user asks to upgrade, update, tidy or clean up that memory, follow [upgrading from 1.x](references/upgrade-from-1x.md). Say first, in a sentence, that the memory is in the older layout and that updating it means upgrading it, then go on unless the user objects. The same guide covers an upgrade that was started and not finished, where `memory/archive/v1/` exists without `MEMORY.md`.
- **Records in another place or format, parallel lines of work, several repositories or work trees:** read the relevant section of [advanced procedures](references/advanced.md).

This skill does not install itself or change tool-global settings, and it grants no permission to commit, push, publish, change Git identity or rewrite history. Authorization from the task still applies.

## Initialize

1. **Locate the project.** Read the task and the project's entry files: `AGENTS.md`, `CLAUDE.md` and any other agent instruction file at its root. Look for an existing `memory/` directory or a pointer to one, in the project and, for a multi-repository workspace or a work tree, in the place those files name. Choose one authoritative location, normally `memory/` at the project root. Do not create a second memory because an agent started in a subdirectory, and do not infer ownership from the first entry of a Git work tree list. If `memory/` already serves another purpose, keep it and settle the location with the user. Leave folders nobody pointed you to unopened, and mention them in the report.
2. **Gather evidence.** Read the relevant documentation, code, configuration and Git state, this conversation, and any older records the user supplied. Read your own tool's global or user-level instructions too, for rules that bind work in this project. You may run cheap checks the project documents, such as its test command, when that settles whether a statement is true; do not build, install, deploy or change project files. Keep track of what you ran and what you only read. Read known sources, not the whole home directory. Mark history you cannot read as unknown; never invent earlier conversations.
3. **Establish local scope.** Do the setup steps under "Git and publication scope" below before writing any memory.
4. **Write the memory.** Write the entries from the [entry template](assets/memory/entry.md), then [now.md](assets/memory/now.md), then [MEMORY.md](assets/memory/MEMORY.md). In `MEMORY.md`, take the rules at the top from the template, changing only the project name and the language. Replace every `{{...}}` field and remove the guidance text. Start with what an incoming agent needs:
   - what the project is and where its parts live;
   - the tracked rule files and when to read each;
   - constraints that no tracked file states, including each rule from a tool's global instructions that changes what an agent does in this project. State the rule itself and name where it comes from; do not merely point at that tool's file. "Commit messages in this repository are in English" or "never push without being asked" is such a rule. The user's cross-project preferences, such as the language of replies or settings of one tool's interface, stay where they are;
   - decisions and their reasons;
   - known pitfalls, including places where the code, the documents and the decisions disagree;
   - repeatable procedures such as local verification or deployment. Record a deployment procedure only from an existing guide or a confirmed repeatable process, and link to the maintained guide rather than copying it.

   Write a few accurate entries rather than many thin ones.
5. **Add the entry pointer.** Merge the [entry block](assets/AGENTS.block.md) into the project's `AGENTS.md`, at the end unless the file already has a place for it. Keep existing rules and scope; do not replace the file. `{{relative_memory_path}}` is the path from the folder that holds `AGENTS.md`, without a trailing slash, normally `memory`. If an existing `CLAUDE.md` needs an import, add `@AGENTS.md` and keep its own content. Do not create adapters for every platform or assume every tool loads `AGENTS.md`. Staging and committing the changed file follow the project's rules and the task; setup does neither by itself.
6. **Check and report.** Run the check below and fix what it finds. Then report in plain words:
   - where the memory is, and how it is kept out of Git and out of published artifacts, saying whether you read the configuration or tested it;
   - what you recorded, entry by entry, and what is unknown or unverified;
   - rules that now exist only in local memory, which a clone will not carry;
   - global or tool-level instructions you copied in, and any that describe a different layout, such as telling agents to start from `memory/rules.md`. Change those only when the task allows it;
   - that a tool which does not load `AGENTS.md` must be pointed at `memory/MEMORY.md`;
   - that memory has no backup of its own, so the machine's backup is its only protection;
   - the next step.

   Do not claim other agents were tested.

## Tidy

Run this when the user asks to update, tidy or clean up a 2.x memory, and at natural pauses in long work.

1. Read `MEMORY.md`, `now.md` and every entry; they are small.
2. Compare them with the code, Git state and tracked documents. Correct what is wrong, mark what cannot be verified, and add lasting facts from recent work and from this conversation that are not recorded yet. As in Initialize, you may run cheap checks the project documents; leave no files behind. Facts about the machine and rules copied from global instructions are checked again when that is cheap and otherwise kept with their date.
3. Merge entries that cover the same topic, split an entry that covers several, and delete entries that no longer apply. Trim a stale restatement of the code to a pointer. When a decision replaces an earlier one, keep the current one and say in a line what it replaced.
4. Rewrite `now.md` after its [template](assets/memory/now.md), with a fresh first line that says what was compared and what was not. It holds only the present state, what waits on the user, the next step, open work that is not scheduled and the last few completed items. Work that is decided but that nobody has asked for yet goes under what waits on the user, not under the next step.
5. Make the index match: every entry listed once, in the section for its type, with a line that repeats its `description`.
6. Run the check and fix what it finds. Then tell the user in plain words: what you corrected, added, merged and deleted; what is left for them; rules and decisions that exist only in local memory or differ from a tracked file; and what you could not verify.

## Check

Run the read-only checker that ships with this skill, giving it the project or its memory directory:

```sh
python3 path/to/project-memory/scripts/check_memory.py path/to/project
```

It needs Python 3.9 or newer and changes nothing. Errors must be fixed; warnings are for review.

- **Errors:** the directory is not in the 2.x layout (1.x memory, or an unfinished upgrade); `MEMORY.md` does not name the convention; `now.md` is missing or empty; an entry is missing from the index, or an index line points at a missing file; frontmatter is missing or wrong; template text is left in `MEMORY.md`, `now.md` or frontmatter; files from the 1.x layout or a `.recovery/` folder remain; Git tracks the directory or does not ignore it; something looks like a credential.
- **Warnings:** an index line differs from the entry's `description`; a section of the index mixes entry types; an entry is listed twice; a `description` that a strict YAML reader would reject; a link target is missing; a file is well past its size target (the index over 200 lines, a state file over 60, an entry over 100, an index line over 300 characters); unexpected files or folders; invisible characters.

It ends with the number of entries of each type, how much an agent reads at the start of a session, and a `RESULT:` line. Given several paths, such as every folder of a workspace, it prints one status line for each project that has memory and a total line; folders without memory are counted, not listed.

Without the script, check by hand: `MEMORY.md` names the convention and lists every entry file exactly once; every entry has the four frontmatter fields, with a `name` equal to its file name without `.md`; nothing without frontmatter remains beside `MEMORY.md` and the state files, in particular no 1.x file such as `rules.md`, `project.md`, `history.md` or `work-*.md`, and no `.recovery/` (an entry with frontmatter may keep an old name such as `deployment.md`); `git ls-files` shows nothing under the memory directory and `git check-ignore` confirms it is ignored; no credential values appear.

The checker verifies structure only. A clean result does not show that the recorded facts are true, which the Tidy pass establishes, or that an upgrade lost nothing, which its coverage step establishes.

## Git and publication scope

At setup, and again when memory is first used in another clone or work tree:

1. Inside a Git work tree, find the local exclusion file with `git rev-parse --git-path info/exclude`; `.git` may be a file. Add an anchored rule for the memory directory's path from the work tree root, keeping what is already there. At an ordinary repository root the rule is `/memory/`.
2. Confirm it: `git check-ignore -v <memory directory>` names that rule, and `git ls-files -- <memory directory>` prints nothing.
3. Read how the project is packaged, synced and deployed, such as packaging manifests, ignore files for uploads and deployment scripts, and confirm that none of them picks up memory. Reading the configuration is the minimum. Setup runs no build, deployment or upload. Say in the report whether you read or tested, and propose any exclusion a tracked file needs; do not edit it unasked.
4. Outside a Git repository, check whether an enclosing repository could track the directory.

Standing rules:

- Every file in generated memory stays uncommitted. Existing source rules keep their own tracking status.
- Ignore rules do not untrack staged or tracked files. Report existing tracking and remove it only with explicit authorization, keeping the local files. Never claim that an ignore entry removed tracking, and never rewrite history on your own.
- Cleanup commands that delete ignored files, such as `git clean -x` and `git clean -X`, delete memory. Never run them in a project that has memory unless the memory directory is excluded from the cleanup. Add a `rule` entry when the project's tooling makes such cleanup likely.
- Do not create a separate or nested repository for memory.
- Whether the root `AGENTS.md` or `CLAUDE.md` is committed follows the project's existing policy and the task's authorization. A fresh clone without memory must still be able to read the shared rules.
- Local exclusion rules do not travel with clones. Moving memory between machines is a separate, deliberate transfer of permitted records.
- Git exclusion does not prevent packaging, syncing or deployment. Keep memory out of outward-facing artifacts and uploads.
- Memory keeps no backup copies of its own. Protection against losing the directory or the disk comes from the machine's own backup. Say so when setting memory up; inspecting the machine's backup settings is not part of this skill.
