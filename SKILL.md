---
name: project-memory
description: Initialize, migrate, and maintain portable local project memory for coding agents. Use for project memory setup, handoffs, progress recording, and substantial memory cleanup. The entire generated memory directory always stays local and is never committed to Git.
---

# Project Memory

Designate one authoritative `memory/` per project for context and local rules. This skill supplies initialization and migration procedures; generated projects must remain usable without the skill installed. Use the user's or project's preferred language for generated content. Keep the filenames stable.

**The entire generated memory directory stays local and is never committed to Git, in every project, including private repositories.** The reusable skill source and templates can be versioned normally.

## Minimal layout

```text
project/
├── AGENTS.md          Entry pointer and read/write obligations
└── memory/           Entire directory stays local
    ├── rules.md      Applicable rules and memory operating instructions
    ├── project.md    Purpose, architecture, milestone overview
    ├── now.md        Current requirements, progress, validation, next steps
    └── history.md    Significant events and decision rationale
```

Start with four files. Add git.md, requirements.md, or decisions.md only when actual content warrants separate files. Add workstream files only for actual parallel work. Preserve existing tracked project rules at their source and reference them rather than creating competing copies or moving them into untracked memory.

## Choose the operation

- Explicitly creating a new project may include memory initialization. Initialize or migrate an existing project when requested. A missing directory during ordinary handoff is not permission to create another memory store.
- With existing memory, follow the project's rules and update the affected records. A skill update is not permission to reset them.
- For migration, substantial cleanup, parallel work, worktrees, or recovery setup, read the relevant sections of [advanced procedures](references/advanced.md).
- This skill does not install itself or modify tool-global settings. It grants no extra permission to commit, push, publish, change Git identity, or rewrite history. Existing task authorization still applies.

## Initialize

1. **Locate the project.** Read task context, project entry files, and existing memory pointers. Identify the repository, multi-repository workspace, or worktree. Choose one authoritative location; do not create duplicates because an agent started in a subdirectory. Do not infer ownership from the first entry in a Git worktree list. If `memory/` is already used for another purpose, preserve it and resolve the location with the user.
2. **Identify evidence.** Read relevant project documentation, code, configuration, Git state, and supplied old memory. Read known relevant sources, not the entire home directory. Capture goals, architecture, current work, requirements, and significant history. Mark unavailable history unknown; do not invent old conversations.
3. **Establish local scope.** Apply the Git and publication rules below. Check tracking, and establish snapshots or a verified local recovery mechanism. Initialization does not authorize history rewriting.
4. **Create useful records.** Adapt [rules](assets/memory/rules.md), [project](assets/memory/project.md), [now](assets/memory/now.md), and [history](assets/memory/history.md). Replace all `{{...}}` fields, remove inapplicable examples, and explicitly mark unknowns. Record the actual initialization event, not fictional earlier sessions.
   Check for existing release guides, deployment workflows, and older operational notes. When there is a relevant guide or a confirmed repeatable procedure, use the [deployment template](assets/memory/deployment.md) to create or update `memory/deployment.md` and link it from `memory/rules.md` with an instruction to read it before deploying. With no deployment material yet, defer the file and its link.
5. **Capture project rules.** Record existing tracked sources, their scope, and when to read them. Put additional local rules in rules.md; split lengthy Git rules into git.md only when needed. Do not import another project's accounts, paths, or policies. Required project rules must not depend on one agent's global configuration. Temporary task permissions, session settings, and one-off restrictions belong in now/history, not permanent rules.
6. **Add the entry.** Merge the [entry block](assets/AGENTS.block.md) into project AGENTS.md, preserving existing rules and scope. Do not replace the whole file. If an existing CLAUDE.md needs an import, add `@AGENTS.md` while preserving its own configuration. Do not pre-create an adapter for every platform or assume all tools automatically load AGENTS.md.
7. **Make runtime instructions self-contained.** Write all routine read/write obligations into the generated rules.md. When enabling advanced behavior, include its applicable operating rules and local locations there. A link to this installed skill, an old chat, or a tool-global directory is insufficient.
8. **Read back.** Check entry pointers, links, evidence, unfinished work, actual tracking and exclusion, recovery setup, and unresolved template fields. Report the authoritative location, reading order, local scope, and remaining unknowns. Do not claim other agents have been tested.

## Git and publication scope

- Every file in generated memory stays uncommitted, including rules, Git policies, project context, workstreams, and recovery copies. Existing source rules keep their original tracking status.
- Inside a Git worktree, prefer local `info/exclude`. Locate it with `git rev-parse --git-path info/exclude`; `.git` may be a file. Merge an anchored rule for the actual relative directory, preserving existing content. At an ordinary repository root this is `/memory/`.
- Check the entire target directory with `git ls-files` and inspect applicable ignore rules. Ignore rules do not untrack staged or tracked files. Report existing tracking and remove it only within explicit authorization, retaining local files. Never claim an ignore entry removed tracking or automatically rewrite history.
- Outside a Git repository, check whether an ancestor repository could track the directory. Do not create a separate or nested repository for memory, or add irrelevant exclusion rules to unrelated child repositories.
- Whether root AGENTS.md or CLAUDE.md is committed follows the project's existing policy and task authorization. Local-only memory does not automatically untrack entry files. A fresh clone without memory must still be able to read existing shared rules.
- Local exclusion rules do not travel with clones. On another machine or worktree, verify memory location and exclusion. Cross-machine handoff requires a separate transfer of permitted records; cloning code does not transfer them.
- Git exclusion does not prevent packaging, syncing, or deployment. Check the actual workflow and exclude memory from outward-facing artifacts and uploads; do not assume a fixed build output directory.

## Routine handoff and writeback

The project rules are the runtime entry. Read rules, project, now, and recent history; if workstream files exist, enumerate active summaries and read relevant details. Verify repository, branch, worktree, code baseline, and uncommitted changes. Code describes current implementation; user requirements and confirmed decisions describe intended behavior. Record discrepancies rather than changing requirements to match defects.

For existing projects adopting the deployment convention, consolidate at the next relevant memory update or deployment task. Preserve original guides and notes in place. Summarize each environment in `deployment.md`, link to the maintained procedure, and add the deployment reading instruction and link to `rules.md`. Where the procedure exists only in scattered records, consolidate verified reusable steps with their sources. Keep individual release results in history or linked evidence.

Checkpoint requirement changes, important decisions, completed significant steps, and changes of direction. At task completion, update all affected records; create no log entry when nothing changed. Without dedicated files, active requirements and acceptance belong in now, decisions and rationale in history, and lasting constraints in rules. Read back updates. Never report plans, unrun checks, or pending releases as completed.

Current state may be rewritten; history is appended. Targets of roughly 60 lines for now, 150 for project, and 8 per history entry are cleanup triggers, not permission to discard evidence or unfinished work. Archive within the same memory directory with original content and an index.

If the authoritative location is inaccessible or unwritable, explain the gap and supply pending writeback text in the handoff. Do not claim it was saved or silently establish another long-term memory store.

## Migration and upgrades

Before migrating, identify old entry points, records, and their actual scope, and preserve recoverable originals. Verify the new directory before replacing old project memory with migration pointers; stop dual writing. Changes to external tool files require task authorization. Tool-generated copies are not authoritative project state.

Generated rules record convention identifier `1.2-local`. Upgrade when requested or justified by a real defect, compare changes, and preserve project-specific constraints. Do not automatically overwrite existing rules. After upgrading, verify the project still operates without this skill.
