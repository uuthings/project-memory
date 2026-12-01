# Project Memory

Portable, local project memory for coding agents.

[中文说明](README.zh-CN.md)

Give a project one `memory/` folder that every agent reads at the start of a session and keeps current while it works: where the work stands, the rules to follow, the decisions made and why, and the mistakes not to repeat. Change agents or tools, and the next one picks up where the last one stopped.

The **skill source** in this repository belongs in Git. The **memory it generates** in your project stays on your machine and is never committed, including in private repositories.

## How it works

```text
your-project/
├── AGENTS.md          Entry pointer; your existing project rules stay
└── memory/            Local only; never committed
    ├── MEMORY.md      A few operating rules and the index: one line per entry
    ├── now.md         Where the work stands and what comes next
    ├── <topic>.md     One small file per topic
    └── archive/       Originals kept after an upgrade; not read at startup
```

- An agent reads two short files at the start of a session, `MEMORY.md` and `now.md`. It opens a topic file only when that file's line in the index touches the task.
- Each topic file holds one thing: a rule, a piece of project knowledge, a decision and its reason, a pitfall, or a reference such as the release procedure. Rules that must always be followed are written out in the index itself, so they are seen every time.
- Agents edit files in place. There are no snapshots, logs or version folders to maintain. A mistake costs one small file, and the index can be rebuilt from the files.
- The operating rules sit at the top of `MEMORY.md`, so an agent needs nothing installed to use memory that already exists.

## Get the skill

Download this repository or clone it:

```sh
git clone https://github.com/uuthings/project-memory.git
```

Keep the complete folder, including its templates, references and scripts.

## Use it

### Set up a project

Give an agent this skill folder and the target project, and send [the setup prompt](prompts/initialize.md). Prefer the agent that already knows the project. It reads the existing instructions, code, Git state and any older records it can reach, then writes real content. Tracked project rules stay where they are and are linked. History it cannot read is marked unknown, not invented.

### Hand off to another agent

Give the next agent the same project files and send [the handoff prompt](prompts/takeover.md). No skill is needed for this step. For a tool that does not load `AGENTS.md`, point it at `memory/MEMORY.md` directly.

### Keep it tidy

Agents record what matters as they work. Now and then, ask for a tidy-up with [the tidy prompt](prompts/tidy.md), or simply say "update the project memory". The agent compares the memory with the real project, corrects it, merges and prunes entries, rewrites `now.md` and makes the index match.

### Upgrade memory made with version 1.x

Version 1.x kept `rules.md`, `project.md`, `now.md`, `history.md` and a `.recovery/` folder of snapshots. To move a project to the current layout, send [the upgrade prompt](prompts/upgrade.md) with the skill available. The agent keeps every original file unchanged under `memory/archive/v1/`, rewrites the records into the new layout, updates the pointer in `AGENTS.md`, removes the leftover snapshots and runs the check. Old projects keep working until you upgrade them; updating the skill never changes a project by itself.

### Check a project's memory

Run the read-only checker with Python 3.9 or newer:

```sh
python3 scripts/check_memory.py path/to/your-project
```

It reports whether the memory is in the current layout, whether every entry is listed in the index and every index line points at a file, whether anything from 1.x is left over, whether Git tracks or fails to ignore the directory, likely secrets, and files that have grown too large. It ends with `RESULT: OK` or the number of errors to fix. The checker looks at structure; whether the recorded facts are true is what a tidy-up is for.

Give it several folders to get one status line for each project that has memory, such as `OK`, `1.x, not upgraded` or `FAILED, 2 error(s)`, and a total at the end. Folders without memory are only counted:

```sh
python3 scripts/check_memory.py ~/code/*/
```

## Use with your agent

- **Native skills:** place or link the complete repository folder in a skill directory your tool supports. Paths and reload behavior differ by tool.
- **File-based use:** let an agent with local file access read `SKILL.md` and the files it links to. Native skill support is optional.

Codex, Claude Code, Hermes, DeepSeek Harness, WorkBuddy and other agents can all use the same files. This is a file convention, not a separate integration for each platform, and we do not claim automatic loading or verified operation on every platform. A cloud-only agent needs a copy or workspace it can reach; it cannot read your machine because the repository is public.

Do not confuse the skill folder, **`project-memory`**, with a project's generated folder, **`memory/`**. The skill and its templates are in English, with Chinese usage documentation, prompts and a Chinese version of the `MEMORY.md` template. Generated memory uses the project's preferred language; file names, frontmatter keys and type values stay as they are.

## What is remembered

- The current task, what waits on you, and the next step.
- What the project is, how it is built and where its parts live.
- Decisions with their reasons, constraints, and pitfalls already met.
- Rules that apply to the project, with pointers to the tracked files that hold them.
- Where things are and how repeatable procedures run, such as a release.

This is working context, not a transcript archive or a progress log. A chat another agent cannot read has to be supplied as a handoff summary. The code shows what exists; confirmed decisions show what is wanted. A difference between them is recorded, not smoothed over.

## Parallel agents and work trees

Parallel lines of work each keep their own state file, named for the module, branch or work tree, with one writer at a time. Topic files are shared and edited in small steps. Plain files give no locking, and separate clones or copied folders are not synchronized. See [advanced procedures](references/advanced.md).

## Privacy and loss

- The whole `memory/` folder is excluded through the repository's local `info/exclude`. An ignore rule does not untrack files that Git already tracks.
- Git exclusion does not stop packaging, syncing or deployment. Setup checks the actual publishing workflow separately.
- Memory records where a credential is kept, never its value.
- Memory has no backup of its own, and commands that delete ignored files, such as `git clean -x`, delete it. Your machine's backup is the protection against losing the folder.
- Cloning the code does not bring memory along. Using it on another machine is a separate, deliberate transfer.

## Repository maintenance

This repository holds reusable instructions, templates and scripts, never real project memory. Before sharing a modified copy, run:

```sh
python3 scripts/check_public.py
python3 scripts/test_check_memory.py
```

The first verifies the public file allowlist, local Markdown links, basic skill metadata and a few private-content patterns. The second runs the checker's own tests. Neither is a full secret scanner or an audit of Git history, and neither installs hooks or CI. Review the actual staged changes and outgoing history before publication.

The convention identifier `2.0-local` names the memory layout, not a software release.

## Contributions and license

See [CONTRIBUTING.md](CONTRIBUTING.md). The upstream repository is maintained by its maintainers and does not accept pull requests. Feedback through Issues is welcome when enabled.

Licensed under the [Apache License 2.0](LICENSE).

Copyright (c) 2026 uuthings. Earlier copies distributed under the [MIT License](https://github.com/uuthings/project-memory/blob/a5203fd5d988c1aa58c06f1772404c6e3bc59cd0/LICENSE) retain that license.
