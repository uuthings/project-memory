# Upgrading memory from the 1.x layout

Use this when a project's memory is in the 1.x layout (`rules.md`, `project.md`, `now.md`, `history.md`, convention `1.x-local`) and the user asks to upgrade it, or asks to update, tidy or clean up that memory. The upgrade rewrites the same records into the 2.0 layout: an index, a current-state file and one small file per topic. Every original file is kept unchanged under `archive/v1/`.

Upgrade one project at a time and finish in one sitting. The upgrade changes only the memory directory and the pointers to it. Do not commit the memory directory, do not edit the frozen originals, and do not start the project's next task as part of the upgrade. The 1.x rule to snapshot a memory file before editing it does not apply during the upgrade: the originals are moved, not edited.

## 1. Prepare

1. Find the project's one authoritative memory directory from its entry files, such as `AGENTS.md` or `CLAUDE.md`. Confirm the layout: `rules.md` is present and `MEMORY.md` is not. If `MEMORY.md` or `archive/v1/` already exists, read "If an upgrade was interrupted" at the end before doing anything else.
2. Read all of it: `rules.md`, `project.md`, `now.md`, `history.md`, any `deployment.md`, `git.md`, `work-*.md` and other files, and list what `.recovery/` and any existing `archive/` hold.
3. Make sure no other session is writing this memory. Ask the user when there is a sign of one: a `work-*.md` file that names an active writer, memory files changed in the last few hours by something other than this session, or other sessions the user mentioned. A statement in the task that nobody else is writing settles it. Without a sign, go on, and say in the report that you assumed no other writer. An upgrade that races with another writer loses that writer's notes.
4. Check the Git state as described under "Git and publication scope" in [SKILL.md](../SKILL.md): the directory must be ignored and none of it tracked. Report tracked files; do not untrack them or rewrite history without authorization.
5. Read the current state the memory describes: the branch, recent commits, and the tracked progress or decision documents it cites. What you write must be true today, not only a reshuffle of old text. As when setting memory up, you may run cheap checks the project documents; record and raise what you find, fix nothing in the project, and leave no files behind. State that lives outside the repository and that you cannot or should not look up again, such as a store listing, a remote or another machine, is carried over with the date of the record it comes from and marked as not checked again.

## 2. Freeze the originals

1. Move every existing file and folder in the memory directory, except `.recovery/`, into a new `archive/v1/`, keeping names and relative positions so links between the old files keep working. Move the files; do not rewrite or reformat them. If a folder named `archive/` already exists, rename it first, create `archive/v1/`, then move the renamed folder in as `archive/v1/archive/`.
2. Sort `.recovery/`:
   - Most of it is earlier versions of the files you just froze. For a file that only grew, such as `history.md`, they add nothing; confirm with a comparison that every line is still in the frozen file.
   - For a file that was rewritten over time, such as `now.md`, earlier versions hold wording that exists nowhere else, but it describes states that were later replaced. These are not kept either. Before letting them go, compare them with the frozen files, by script when there are many, and read the ones that hold lines found nowhere else; a changed time stamp is not a rewrite. Note anything unfinished that the final version lost.
   - Keep whatever is the full text of something else: files the old memory points to by name, such as the complete record of a finished work line; originals from an earlier migration; every subfolder; and anything you cannot place. Move these to `archive/v1/.recovery/` under their old names, so links in the frozen files still lead to them.
3. From here on `archive/v1/` is read-only by agreement; leave file permissions as they are. It is the fallback for every later step.

## 3. Write the new memory

Write from the frozen originals and the current project state, using the templates for [MEMORY.md](../assets/memory/MEMORY.md), [now.md](../assets/memory/now.md) and [entries](../assets/memory/entry.md). Distil rather than copy: the originals keep the full wording, so the new files hold only what an agent still needs.

| In the 1.x memory | Becomes |
|---|---|
| `now.md` and the headers of active `work-*.md` files | `now.md`: the present state, what waits on the user, the next step and the last few completed items. Lines of work that still run in parallel each get a `now-<identifier>.md` (see [advanced procedures](advanced.md)). |
| `rules.md`: the list of project rule sources and the reading order | One `rule` entry that names the tracked rule files and when to read each |
| `rules.md`: constraints for this project that no tracked file states | `rule` entries, one per constraint |
| `rules.md`: general instructions for reading, updating, snapshotting and archiving memory | Dropped. The top of `MEMORY.md` replaces them. Habits and verified facts of this project that sit among them become entries. |
| `project.md` | `project` entries: what the project is and its scope, the architecture and key locations, a short milestone list |
| `deployment.md`, `git.md` and other procedure files | `reference` entries, one per procedure or environment. Link to a maintained guide instead of copying it. Constraints stated in such a file become `rule` entries. |
| `history.md` and finished `work-*.md` files | Decisions that still hold, with their reasons, become `decision` entries. Mistakes and surprises worth avoiding become `pitfall` entries. Major steps join the milestone list. The day-by-day account stays in `archive/v1/` only. |
| Sections of lessons, tips or notes, wherever they sit | `pitfall` or `reference` entries, by topic |
| Anything else | The entry type that fits, if a later session would act differently for knowing it |

- **Open items.** Carry over every unfinished task, open question, constraint, unverified claim and item waiting on the user. These are what an upgrade loses most easily. Look for them in the kept full-text records as well, such as a finished work line: scan for marks of open work and check each one against the tracked documents and the new memory. Open work outside the current goal goes in the last section of `now.md`.
- **No duplication.** Leave out what the code, Git history or tracked documents already record, and link to them. A decision that a tracked decision log already holds needs no entry: one index line can point straight at the log.
- **Sources.** Keep the source where the old text had one: who decided, when, and on what evidence. Do not turn a plan into a fact or a pending release into a finished one.
- **Rules.** The index line of a `rule` entry must be enough to follow the rule without opening the entry. Split an entry whose rules do not fit one sentence.
- **Rules from global configuration.** Keep the ones the 1.x memory already carried. Add another only when an agent without that configuration would do the wrong thing in this project. Name the source in the entry and list in the report what came from global configuration. Preferences about one tool's own interface are not project rules.
- **The archive.** Add one `reference` entry for it: what `archive/v1/` contains, the date of the upgrade, and when to look there, such as for the dated history or the full text of a finished work line. Finish this entry after step 5, when you know what was kept and what was deleted, and bring its index line up to date.
- **The index.** Write `MEMORY.md` last. Take the rules at its top from the template, changing only the project name and the language, and keep the convention identifier, file names, frontmatter keys and type values exactly as given. Then add one index line per entry in the matching section, repeating the entry's `description`.

Prefer a modest number of accurate entries. Each should fit on a screen.

## 4. Update the pointers

1. In the project's `AGENTS.md`, replace the 1.x memory block with the current [entry block](../assets/AGENTS.block.md). The 1.x block is the section that tells agents to read `rules.md`, `project.md`, `now.md` and recent history at the start of each session, and to read the summaries of workstream files. Keep every other rule in the file. If the project added its own wording to the block, such as a reading order or the old file names, rewrite those sentences for the new layout; an instruction about `work-*.md` files now refers to the `now-<identifier>.md` state files.
2. Search the project's tracked files for other instructions that describe the old layout. Start from the files that mention the memory directory and look there for every file name the old directory had, with or without the directory in front: `rules.md`, `project.md`, `history.md`, `deployment.md`, `git.md`, `work-*.md`, `.recovery/` and the rest. Where a tracked document points at such a file, either keep that name for the entry that replaces it or correct the pointer. A mention in a changelog or dated record stays as it is.
3. For pointers outside the project, list the ones your own session shows you, such as the global instructions you were given or your tool's own memory for this project. Change them only when the task allows it. Do not search the user's home directory for more; say that other tools' stores were not searched.
4. Whether a changed tracked file is staged and committed follows the project's rules and the task's authorization; the upgrade does neither by itself. Tell the user the state of each changed tracked file, including a staged copy that still carries the old pointer.

## 5. Verify, clean up and report

1. **Coverage.** Go through each frozen file section by section, including the full-text records kept from `.recovery/`, and confirm every item is in one of three places: the new memory; the code, Git history or a tracked document; or deliberately in the archive only, as with routine history, finished work and superseded plans. Unfinished work, constraints, open questions and anything waiting on the user must be in the first group. Fix gaps now.
2. **Snapshots.** Delete what is left in `.recovery/` and the folder itself. Do this only after the coverage step. Then finish the archive entry.
3. **Check.** Run `python3 <skill folder>/scripts/check_memory.py <project or memory directory>` and fix every error. Review the warnings. A clean result means the structure is right. It does not show that nothing was lost; only the coverage step does that.
4. **Read it as a newcomer.** Read `MEMORY.md` and `now.md` once more. Could an agent that has never seen the project pick up the work from these two files and the entries they point to?
5. **Leave the follow-ups visible.** Put what the upgrade itself leaves for the user, such as outside pointers to change or an uncommitted `AGENTS.md`, under what waits on the user in `now.md`.
6. **Report** in plain words: where the memory is; how many entries of each type it has; what was left in the archive only; what was deleted, and which of it exists nowhere else; what you corrected against the code; rules that exist only in local memory; which pointers you changed and which the user needs to change; anything you could not verify; and that the snapshots are gone, so the machine's backup is now the memory's only protection. Then stop.

## If an upgrade was interrupted

- `archive/v1/` exists and `MEMORY.md` does not: the originals are already frozen. Continue from step 3 with them; do not move anything a second time.
- Both exist: run the check and finish whatever it reports, such as leftover 1.x files, a remaining `.recovery/` folder or entries missing from the index. Then do steps 4 and 5.
