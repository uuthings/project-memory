# Project Memory

Portable, local project memory for coding agents.

[中文说明](README.zh-CN.md)

Keep project context, rules, decisions, and progress in one local `memory/` directory. Initialize it once, then let another agent read it and continue working. Routine handoffs do not require this skill to be installed.

The **skill source** belongs in Git. The **project memory it generates** stays local and is never committed, including in private repositories.

## Get the skill

Download this repository or clone it:

```sh
git clone https://github.com/uuthings/project-memory.git
```

Keep the complete folder, including its templates and references.

## Quick start

### 1. Initialize an existing project

Give an agent access to this complete skill folder and the target project. Ask it to read [SKILL.md](SKILL.md), then send [the initialization prompt](prompts/initialize.md). Prefer the agent that already knows the project.

The agent checks existing instructions, code, Git state, and accessible history before writing useful records. It preserves tracked project rules and links to them. Missing historical context is marked unknown, not reconstructed as invented conversations.

```text
your-project/
├── AGENTS.md                 Entry pointer; existing project rules remain
└── memory/                   Local only; never committed
    ├── rules.md              Project rules and memory maintenance instructions
    ├── project.md            Goals, architecture, and milestone overview
    ├── now.md                Current task, progress, verification, next steps
    └── history.md            Significant events and decision rationale
```

Extra files are added only when needed: for example, `git.md` for lengthy Git rules or `work-<workstream>.md` for genuinely parallel development. Recovery snapshots stay inside `memory/.recovery/` and are excluded from routine reading.

If the project has a deployment guide or a confirmed deployment procedure, `memory/rules.md` links to `memory/deployment.md`. Use one document with a section for each actual environment. Keep existing guides in place and link to their detailed steps from a brief summary. At the next relevant memory update or deployment, verify reusable steps found in older notes and add them to the corresponding section.

### 2. Hand off to another agent

Give the next agent access to the same project files and send [the handoff prompt](prompts/takeover.md):

> Read `memory/rules.md`, follow its reading order and project rules, check the current code and workstream state, then continue the assigned task. Save significant progress and update the affected memory before finishing.

No skill installation is needed for this step. `memory/rules.md` contains the operating instructions. For tools that do not load `AGENTS.md`, explicitly point them to that file or directly to `memory/rules.md`.

### 3. Keep using the same directory

Agents checkpoint important progress and update relevant records at task completion. Install or supply the skill again when initializing another project, migrating old memory, or doing substantial restructuring. Updating the skill does not automatically overwrite existing project records.

## Use with your agent

There are two ways to provide this skill:

- **Native skills:** place or link the complete repository folder in a skill directory supported by your tool. Follow that tool's installation instructions; paths and reload behavior vary.
- **File-based use:** let an agent with local file access read `SKILL.md` and the linked resources directly. Native skill support is optional.

Codex, Claude Code, Hermes, DeepSeek Harness, WorkBuddy, and other agents are potential consumers of the same files. This is a file convention, not a separate integration for each platform. We do not claim automatic loading or verified operation on every platform. A cloud-only agent needs an explicitly accessible copy or workspace; it cannot read your machine simply because the repository is public.

Keep a single maintained source for the installed skill where practical. Do not confuse the skill folder, **`project-memory`**, with a project's generated folder, **`memory/`**.

The skill and templates use English. Chinese usage documentation and prompts are provided. Generated memory should use the project's preferred language; the Markdown filenames stay stable.

## What is remembered

- Current requirements, acceptance criteria, completed work, and next steps.
- Project purpose, architecture, key locations, and a concise milestone history.
- Decisions, rationale, constraints, and verified outcomes.
- Applicable project and Git rules, with references to existing tracked sources.

This is structured context, not a full conversation archive. Another agent's inaccessible chat history must be supplied as a handoff summary. Code shows current implementation; requirements and confirmed decisions show intended behavior. A discrepancy is recorded rather than silently changing requirements to match a bug.

## Parallel agents and worktrees

Parallel work uses separate records identified by module, repository, branch, or worktree—not agent brand. Each record has one coordinated writer. Shared records are consolidated only with coordinated ownership; there is no automatic locking or permanent coordinator requirement.

Separate clones or copied directories are not synchronized automatically. Worktrees must resolve an explicit authoritative memory location and respect access and ownership. See [advanced procedures](references/advanced.md).

## Local privacy and recovery

- The entire generated `memory/` is excluded using the repository's local `info/exclude` where applicable. Ignoring a file does not remove existing Git tracking.
- Existing tracked rules remain at their original paths. Whether `AGENTS.md` or `CLAUDE.md` is committed follows the target project's policy.
- Git exclusion does not prevent deployment or upload; initialization checks the actual publishing workflow separately.
- Record where credentials are configured, not active passwords, keys, or tokens.
- Keep verified local recovery or snapshots before editing existing records. Same-disk snapshots are not protection against disk loss.
- Cloning code does not transfer memory. Cross-machine use requires a separate, deliberate transfer of permitted local records.

## Repository maintenance

This repository contains reusable instructions and templates, never real project memory. Before sharing a modified copy, run with Python 3.9 or newer:

```sh
python3 scripts/check_public.py
```

This dependency-free check verifies the public file allowlist, local Markdown links, basic skill metadata, and a few private-content patterns. It is not a comprehensive secret scanner or an audit of Git history. It does not install hooks or CI. Review the actual staged changes and any outgoing history before publication.

The convention identifier `1.2-local` identifies the memory format, not a published software release. Existing projects require an intentional migration when adopting changed rules.

## Contributions and license

See [CONTRIBUTING.md](CONTRIBUTING.md). Changes to the upstream repository are maintained by its maintainers; pull requests are not accepted. Feedback through Issues is welcome when enabled.

Licensed under the [MIT License](LICENSE).
