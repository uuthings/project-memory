# Project memory

Convention: project-memory 2.0-local. Project: {{project_name}}. This directory stays on this machine: never commit it, and keep it out of builds, sync and uploads.

- **Start of a session:** read this file and [now.md](now.md). Every line under "Must follow" is a rule for all work: follow the line, and open its entry for the reason and the details before you do what it covers. Open any other entry when its line touches your task, before you act on that part.
- **Recording:** one topic per file. When you learn something that will matter later (a rule, a decision and its reason, a pitfall, where something lives), update the entry that covers it. If none does, add `<short-kebab-name>.md` with the frontmatter described below and one line in the matching section here. When an entry is wrong or no longer true, fix or delete it together with its line.
- **State:** `now.md` says where the work stands and what comes next. Rewrite it when that changes and before you stop. It is not a log.
- **Truth:** record what actually happened. A check that did not run has not passed; a release that is pending is not live. The code shows what exists and confirmed decisions show what is wanted. When the code, the documents and the decisions disagree, record the difference in the entry and in `now.md` and raise it; do not quietly make one match the other.
- **Leave out** anything the code, Git history or tracked documents already say. Link to the source instead; a line in this index may point straight at such a document. Leave out every secret too: name where a credential is kept, never its value.
- **Editing:** change files in place with small edits, and re-read a file first if another session may have touched it. There are no backup copies, so never restore a file from an older copy of it and never run cleanup that deletes ignored files here, such as `git clean -x`.
- **Size:** keep this file under 200 lines, `now.md` near 40 lines and an entry near 60. An index line is one sentence of at most 300 characters. Elsewhere, break a long paragraph into short lines or a list. Split or trim before a file outgrows this.
- **Tidying:** when asked to update or tidy this memory, read all of it, check it against the project, correct what is wrong, merge or delete entries, rewrite `now.md` and make this index match the files. The `project-memory` skill has the full procedure and a checker; use it when it is available.
- **If this directory is missing or unreadable,** say so and work from the project's tracked rules. Do not start a second memory elsewhere.

Entry frontmatter is four one-line fields: `name` (the file name without `.md`), `description` (one sentence, the same text as the entry's line in this index, naming what a reader would look for in the entry), `type` (`rule`, `project`, `decision`, `pitfall` or `reference`) and `updated` (the date of the last change, as YYYY-MM-DD). Each entry gets one list line here: a link to its file, a dash, and the description.

## Must follow

{{One list line per `rule` entry, in the form `- [release-freeze](release-freeze.md) — Do not merge to main during a release freeze; ask the maintainer first.` The sentence states the rule itself and when it applies, because this line is all an agent is sure to read. Include one entry that names the project's tracked rule files and when to read each.}}

## Project

{{`project` entries: purpose and scope, architecture and key locations, milestones.}}

## Decisions

{{`decision` entries: confirmed requirements and decisions that still shape the work, each with its reason.}}

## Pitfalls

{{`pitfall` entries: what went wrong or is easy to get wrong, and how to avoid it.}}

## References

{{`reference` entries: where things live and how repeatable procedures run, such as deployment. In every section, replace the guidance with the entry lines, or with "None yet" when the section has no entries.}}
