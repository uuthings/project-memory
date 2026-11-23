# Project rules and memory maintenance

Convention: 1.2-local. Project: {{project_name}}. Authoritative directory: {{memory_location_relative_to_project_or_workspace}}.

This directory stores project memory and local rules. Its entire contents are never committed to Git. An incoming agent can follow this file without the initialization skill installed.

## Read before working

1. Read this file, project.md, now.md, recent history.md entries, and the startup rules listed below.
2. If work-*.md files exist, enumerate active summaries and cross-workstream effects; read details relevant to the task. The now index alone may be stale.
3. Verify repository, branch, worktree, code baseline, and uncommitted changes; inspect relevant diffs. Without Git, inspect actual files. A difference signals a need to check, not proof that memory omitted work.
4. Read applicable Git rules before branch, code, version, or commit operations. If memory or records are missing, report the gap and read existing project rules; do not silently initialize or create another store.

## Rule sources and scope

{{List existing tracked rule sources: relative paths, repository/worktree scope, and reading triggers. Write none if absent. Preserve their tracking status.}}

{{Add only applicable local development, testing, validation, and Git constraints. Lengthy Git rules may use git.md with explicit reading triggers.}}

Existing tracked rules remain maintained at their source. Memory references them. Different worktrees use their applicable versions. Report conflicting sources and scope; do not resolve conflicts merely by file time or an old summary.

Keep lasting project constraints here. A task's authorization, temporary restriction, or tool session setting belongs in now/history and does not automatically become a lasting policy.

Code and validation describe implementation; explicit user requirements and confirmed decisions describe intended behavior. Record discrepancies rather than rewriting requirements to match a bug. Historical permissions do not automatically authorize new operations.

## Deployment

{{If deployment.md exists, insert a relative link to it here. Otherwise state that the next memory update or deployment task that identifies an existing guide or confirmed repeatable procedure should create deployment.md and link it here.}}

Before deploying to a documented environment, read its section in `deployment.md` and follow the procedure. Verify the actual target and version or artifact against the current task.

Keep one section per actual environment, with shared steps written once. Identify the deployment entry point, verification, and rollback for each target. Preserve existing guides and older notes, link to the maintained instructions, and consolidate verified steps from scattered records. When the procedure changes, update the affected section. Keep results for a single release in history or linked evidence.

## During work and at completion

- Save important requirements, decisions, progress, and direction changes promptly. Before a long operation that may be interrupted, record known state and the next step.
- Normally use now for active requirements, acceptance, progress, validation limits, unfinished work, and next steps; history for decisions and rationale; this file for lasting constraints. Split dedicated files only when needed and leave links.
- At task completion, update affected records and append significant actual events. No change means no invented log. Do not mark unrun checks passed or unfinished deployments live.
- Verify actual state before continuing. Git cannot recover unsaved discussions; mark unknowns. If writing is blocked, provide pending text without claiming it was saved.
- References to tasks, requirements, or decisions include a brief meaning and a locatable source, not just an identifier.

## File ownership and growth

Writing mode: {{single_workstream_in_now_or_enabled_workstreams_and_ownership}}.

Rough targets: now 60 lines, project 150 lines, history entries 8 lines. History is append-only during routine work; append corrections with references rather than replacing it with an old copy. Archive within this directory, preserving original content and an index. Do not remove unfinished work or sole evidence to meet a line target.

For a single workstream, an explicit handoff with no concurrency evidence allows normal takeover without repeated confirmation or another file. Actual parallel work uses work files distinguished by repository, module, and branch. Each file has one coordinated writer. Before enabling that mode, document ownership, shared consolidation, and exit rules here. Workstream state must be directly usable without a permanent coordinator.

## Local storage and recovery

All contents stay uncommitted, including rules, context, and history. Local Git exclusion: {{actual_info_exclude_location_and_relative_rule_or_outside_Git_explanation}}. Tracking check: {{time_and_result_or_unresolved_tracking}}.

Ignoring tracked files does not untrack them. Report staged or tracked memory and resolve only within explicit authorization; preserve local files and do not rewrite history. Root AGENTS/CLAUDE entries retain their existing project policy.

Recovery: {{verified_local_recovery_method_or_default_snapshots_and_verification_status}}.

Without a verified alternative, before each edit of an existing memory file, save its current contents in `.recovery/` using a timestamp and unique identifier. A new file has no previous version. Verify the snapshot before editing; do not overwrite sole evidence after a failed backup. Long sessions also snapshot each edit.

Retain the latest 20 ordinary snapshots per file plus the latest confirmed-good recovery point. Rotate ordinary snapshots only after verifying a new one. Preserve migration originals until migration is checked. When establishing recovery, restore a snapshot to a temporary location and compare, never over the live record. State any unverified gap. Snapshots cannot recover unsaved chats or protect against same-disk failure.

Build, sync, and deployment exclusion: {{actual_mechanism_and_verification_status}}. Git ignoring is not packaging protection. Sensitive operational context may use local.md when needed; record secure configuration locations, not active passwords, keys, or tokens.

Cloning code does not transfer memory. Cross-machine use needs a separate transfer of permitted records. A worktree missing memory follows and verifies its declared location; writing still requires access and coordinated ownership. Do not automatically copy another memory store.
