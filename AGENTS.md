# Repository maintenance

This repository is the reusable Project Memory skill, not a user's project memory.

- Keep the skill name `project-memory` and the generated directory name `memory/` distinct.
- Never commit real project memory, local backups, credentials, machine configuration, or private conversations. Examples and test data are synthetic.
- Preserve existing user-project rules at their tracked source. Generated memory must work without an installed skill: the operating rules live at the top of the generated `MEMORY.md`.
- Maintain English skill instructions and templates; generate memory in the user's preferred language. Keep both language versions of the usage prompts and of the `MEMORY.md` template consistent.
- Changes to the installed skill do not authorize overwriting existing project memory or modifying other agents' global settings. Projects move to a new convention only through an explicit upgrade.
- Run `python3 scripts/check_public.py` and `python3 scripts/test_check_memory.py` for package changes. Review staged content and outgoing history separately before publishing; these scripts are not a full secret scanner.
- Upstream changes are maintainer-only. Do not add PR invitations or publish, push, change repository settings, or create a release without task authorization.
