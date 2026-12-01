# Advanced procedures

Read only the section the project needs. When you turn on a mechanism described here, record how it works in this project as a `rule` entry, so the next agent can follow it without this skill.

**The entire generated memory directory stays local and uncommitted in every case below.** Repository visibility never creates an exception.

## Parallel work

One line of work uses `now.md`. Changing tools or agents is not a reason to split it. Split only when separate tasks really run at the same time, such as two sessions on different branches or modules.

- Give each running line its own state file, `now-<identifier>.md`, named for the module, branch or work tree, not for the agent brand. It has the same shape as `now.md`, and one session writes it at a time.
- `now.md` then becomes the overview: what the project is doing as a whole, and one line per running line with a link to its file. Update it when a line starts, finishes or changes hands.
- Entries are shared. Any session may add or correct one with a small in-place edit after re-reading the file. Two sessions that both need to rework the same entry agree on who does it, because plain files give no locking.
- Record a new decision or pitfall as an entry when it happens; do not hold it in a state file until the end. A proposal that still waits for the user stays in the state file, marked as pending.
- Taking over a line needs a sign that its last writer has stopped: an explicit handoff, or the user saying so. An old timestamp is not proof.
- When a line finishes, move anything durable into entries, add its outcome to the milestone list if it matters, delete its state file and remove its line from `now.md`. When only one line is left, fold it back into `now.md`.

## Multiple repositories and work trees

- A project has one authoritative memory location. For several repositories that form one product it is normally the workspace root that contains them; for several work trees of one repository, the main checkout. The entry file in each place names the location by a relative path or a non-private identifier. Keep machine-specific mappings local.
- Do not assume that an arbitrary parent folder, or the first work tree in a list, owns the memory. Follow the pointer, and ask when there is none.
- Memory stays local even when the workspace root is not a Git repository. Check that no enclosing repository can pick it up.
- Starting in a child repository may not load the workspace's entry file. Add a pointer there or have the user name the location; do not depend on one tool's upward search.
- When work trees share one memory, each state file says which repository, branch, work tree and commit it describes, and an entry that holds for one branch only says so. Verify against the current work tree before applying a summary written for another.
- A new work tree or clone normally has no memory. Read the tracked rules and resolve the declared pointer. Missing local files are not a reason to start a second memory.
- A copied memory directory is not synchronized with its source. Decide which one is authoritative before anyone writes.
- Before an authorized cleanup of a work tree, make sure it does not hold the only copy of the memory or notes that were never recorded. This skill does not authorize deleting work trees.

## Bringing in records from elsewhere

Use this for memory kept in another place or format: a tool's own memory store, a folder of notes, an older hand-written handoff file. Memory in this skill's 1.x layout has its own guide, [upgrading from 1.x](upgrade-from-1x.md).

1. Work only within what the user asked for. Finding old notes is not permission to move or delete them.
2. List the sources and who owns each. Compare them with the code and Git history, and tell apart what the user confirmed, what was built, what was only planned and what is unknown.
3. Keep the originals. Sources inside the memory directory move unchanged to `archive/<label>/`; sources elsewhere stay where they are. Never copy live credentials into memory or its archive; record where they are kept.
4. Write `now.md` and the entries from the sources as in the skill's Initialize steps. Then replace the old pointers with a dated note that says where the memory now lives, and stop writing to the old place.
5. Tracked rule files stay tracked and in place, and memory links to them. Report old memory that Git tracks; do not hide it behind an ignore rule or rewrite history.
6. A tool's own memory may keep a pointer to the project memory and the user's cross-project preferences. Change such a store only with authorization, and never erase other projects' records.
7. Check coverage, then report what was brought in, what was left as it was and what could not be verified.

## Growth

Size targets are a signal to tidy, not a number to reach by cutting. Never meet them with very long lines or by dropping unfinished work or evidence.

- **The index nears 200 lines.** Merge entries on the same topic, delete those that no longer apply and shorten each line to a sentence. If it is still long, the project has several areas: group the lines under sub-headings by area.
- **An entry outgrows a screen or two.** It covers more than one topic. Split it and give each part its own index line.
- **`now.md` keeps growing.** It is being used as a log. Move durable facts to entries and drop completed items beyond the last few; a project that wants a full progress log keeps it in a tracked document.
- **A record is worth keeping word for word,** such as a long investigation or the full account of a release. Put it in `archive/` as a dated file and add one `reference` entry that says what is there. Nothing in `archive/` is read at the start of a session.
- **The convention changes.** A newer version of this skill may change the rules at the top of `MEMORY.md`. Updating the installed skill does not change existing projects. When the user asks to bring a project up to date, replace the rules at the top from the current template, keep the project's own index and entries, and update the convention identifier.

## Loss and recovery

Memory keeps no copies of itself, and Git does not hold it. It is protected by three things: each file is small, the important facts also exist in the code and tracked documents, and the machine has its own backup.

- **An entry is wrong or damaged.** Rebuild it from the code, Git history, tracked documents and `archive/`, and say in the entry what could not be confirmed.
- **The index is damaged.** Rebuild it from the entries' frontmatter, one line per file with the `description` as its text, and restore the rules at the top from the template.
- **The whole directory is gone.** Restore it from the machine's backup if there is one. Otherwise initialize again from the evidence that remains, and mark earlier history as unknown.
- **To make loss less likely,** keep the directory out of cleanup commands that delete ignored files, check before removing a work tree, and remind the user that the machine's own backup is the only protection. Inspecting backup settings is not part of this skill. A user who wants older versions of their memory can keep their own backup of the directory outside the project; that is their arrangement, not part of this convention.
