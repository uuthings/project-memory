## Project memory

Project memory lives in `{{relative_memory_path}}/`. The whole directory stays local and is never committed to Git.

At the start of each session read `{{relative_memory_path}}/MEMORY.md` and `{{relative_memory_path}}/now.md`, then follow the short rules at the top of `MEMORY.md`: open the entries your task touches, record what will matter later, and bring `now.md` up to date before you stop.

If the directory is missing (a fresh clone, a new work tree, another machine), say so and work from the tracked rules in this file. Do not invent history or start a second memory somewhere else.
