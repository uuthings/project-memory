# Advanced procedures

Read only sections relevant to the project. When enabling a mechanism, write its applicable operating rules, scope, and concrete locations into `memory/rules.md` or a linked file in the same directory. Incoming agents must not need to locate this skill again.

**The entire generated memory directory always stays local and uncommitted, including rules, history, workstreams, and recovery copies.** Repository visibility never creates an exception.

## Parallel workstreams

A single workstream continues using now. Changing tools or agents is not a reason to create a workstream file. Enable this mode only for genuinely separate ongoing or parallel tasks.

### Transition and ownership

1. At a coordinated opportunity to update shared files, move active work into `memory/work-<identifier>.md`; now becomes a project overview and index with consolidation time.
2. Identify work by repository, module, branch, or worktree, not agent brand. Parallel branches of the same module cannot share one writable record.
3. Each file has one coordinated writer at a time. In single-workstream mode, an explicit handoff with no evidence of concurrency allows takeover without another confirmation.
4. With known concurrent sessions, a request to take over the project does not mean all previous writers stopped. Confirm the relevant workstream has been handed off. If there is specific doubt about shared writes, read and coordinate first; a stale timestamp is not proof of abandonment.

A workstream's short header records its identifier, writer or handoff status, update time, code baseline, goal and acceptance, progress, validation limits, next step, and cross-workstream effects. Append significant events below. Archive long records using the history procedure, rather than putting their full contents in startup context.

### Work and consolidation

- After enabling this mode, each workstream writes its own record, even when only one session is temporarily active. Verify mode and ownership before editing.
- Workstream records directly support handoff. Enumerate actual `work-*.md` files and read active headers and relevant details, even if the now index omits a link.
- Record new requirements and decisions with sources in the workstream first. Mark cross-workstream effects. Proposals awaiting confirmation are not established rules; unconsolidated but saved changes must remain discoverable.
- Update shared rules, requirements/decision summaries, now, and history only with coordinated single-writer ownership. Any session can consolidate once; a permanent coordinator is unnecessary.
- Finishing a task, appearing to be the last writer, or receiving a general cleanup request is not proof of exclusive access. If coordination is unavailable, preserve workstream records and mark gaps in shared summaries.
- Preserve provenance and scope when consolidating, resolve duplicate identifiers, and explicitly retain unresolved conflicts. The newest timestamp does not automatically win a requirements dispute.
- To exit this mode, coordinate consolidation of active workstreams and verify it before marking old records complete or archived. Deleting files can lose unconsolidated state.

Patches, rereading, and appending reduce accidental overwrites but do not provide an atomic lock across arbitrary tools. Coordinate shared writes; do not claim automatic concurrency safety.

## Recovery snapshots

Memory is excluded from Git, so code history is not its backup. Reuse an existing verified local recovery mechanism if available and document location, coverage, and restoration steps in rules.

Otherwise use these defaults:

1. Before every edit of an existing memory file, save its current contents under `memory/.recovery/`, with the original file identifier, time, and a unique identifier. Avoid collisions from concurrent or rapid updates. New files have no previous version.
2. Verify the snapshot before editing the original. If necessary recovery cannot be preserved, address the gap before overwriting sole evidence. Read back the edit as well.
3. Keep the latest 20 ordinary snapshots per file and the latest confirmed-good recovery point. Rotate ordinary snapshots only after verifying a new snapshot; retain migration originals until migration has been checked.
4. When first establishing recovery, restore one snapshot to a temporary file, compare it, and remove that temporary file. Never overwrite live memory to test recovery. Record unverified gaps.
5. For actual restoration, coordinate an idle target, preserve its current version, restore the selected snapshot, verify it, and append a recovery event. Do not silently replace newer work with an older snapshot.

Recovery copies are neither public nor startup reading, and are not a second authoritative store. Long sessions must snapshot edits throughout the session. Snapshots only cover saved content, do not protect against same-disk failure, and do not guarantee a fixed loss bound.

## Multiple repositories and worktrees

- An entry identifies the single authoritative memory location and owning project. Prefer relative paths or nonprivate identifiers; keep necessary machine-specific mappings local. Do not assume an arbitrary parent or first-listed worktree owns memory.
- Memory stays local even when the workspace root is not a Git repository. Existing tracked rules remain at their source and are referenced, so a fresh clone retains its shared constraints.
- For memory inside a repository, use local `info/exclude` and check actual tracking. Report existing tracking; ignoring does not untrack files or authorize history rewriting. These operations apply to project initialization, not merely distributing this skill package.
- Starting in a child repository may not load workspace entry instructions. Supply the entry pointer or have the user identify the location; do not depend on a tool's global upward-search behavior.
- Shared memory across worktrees distinguishes repository, branch, worktree, and code baseline per workstream. Scope rules and architecture references too. Verify the current worktree's applicable sources rather than imposing main-branch summaries on every branch.
- New worktrees normally lack local memory. Read existing repository rules and resolve declared memory pointers; do not initialize a second store merely because local files are absent.
- Write only after verifying location ownership, access, and single-writer coordination. If blocked, report the gap and provide pending text in the handoff rather than bypassing access or claiming a saved update.
- Manually copied memory directories are not synchronized state. Resolve authority before sharing. Tracked rules in each branch still apply in their own scope.
- Before authorized worktree cleanup, preserve uncommitted code and unconsolidated records as appropriate. Automatic worktree cleanup is not a reason to delete sole memory. This skill does not authorize worktree deletion.

## History and growth

Targets of about 60 lines for now or a workstream header, 150 for project, and 8 per historical summary are cleanup triggers, not hard truncation limits. Do not evade them with huge lines or discard acceptance evidence and unfinished work.

1. Separate current state from past events while retaining active goals, constraints, and next steps.
2. Append history during normal work. Append corrections with references; do not overwrite the whole file from an old copy.
3. Before archiving, preserve a recovery version. Move older records to clearly dated files within memory, retaining provenance, order, and content.
4. Compare against the original to verify archive completeness. Leave a milestone overview and searchable index in project or history, then shorten current records.
5. Historical archives remain readable on demand; snapshots are for restoration. Snapshot retention limits do not apply to project history.

Split requirements and decisions into dedicated files when warranted, preserving identifiers, sources, status, acceptance, and supersession links. Replace original duplicate text with references rather than maintaining conflicting copies.

## Migration and convention upgrades

Operate only within requested initialization, migration, or upgrade scope. An old template, missing file, or tool-native memory discovery is not permission to move or delete records.

1. Inventory the specified project's old memory, entries, and rule sources. Verify ownership and compare code/Git evidence. Distinguish user confirmation, implementation, historical plans, and unknowns.
2. Preserve recoverable originals. Verify Git and publication exclusions before importing permitted content. Active credentials belong in secure configuration, not new memory or ordinary migration archives; preserve sensitive sources through an appropriate secure mechanism rather than copying secrets into plain-text backups.
3. Preserve tracked rules in place with references. Do not move their body into local memory or create competing editable copies. Report tracked old memory rather than concealing it through ignore rules or rewriting history.
4. Verify coverage of current tasks, requirements, decisions, known history, evidence links, and unfinished work. Mark unverified historical claims; do not fabricate conversations.
5. Once new memory is usable, replace applicable old entries with dated migration pointers. Preserve full permitted originals in recovery or history archives, stop dual writing, and leave unrelated global settings alone.
6. Compare convention changes and preserve compatible project-specific rules. Put enabled read/write, parallel work, recovery, and local-only rules into the project itself. Updating only the installed skill is insufficient. Neither old templates nor project-specific exceptions may permit committing memory under this convention.
7. Record the scope, evidence, and unresolved gaps. Do not overclaim entry loading, concurrency, or recovery validation. A convention upgrade does not revalidate every project fact.

Tool-native memory may retain a project pointer and cross-project user preferences. Modifying those stores requires authorization and preservation of relevant content; do not erase other projects or global preferences.
