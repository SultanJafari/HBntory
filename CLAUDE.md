# Instructions for Claude sessions in this repository

Project: HBNTORY — multi-branch retail inventory system (Holberton team project).
Team: Abdullah Almuqbali, Mohammed Alzouman, Sultan Jaafari.

## Repository layout: two branches, two folders (team decision 2026-12-03)
| Branch | Contains | Local folder (example) |
|---|---|---|
| `Communication` | This file, `docs/` (decisions, plans, meetings, progress log) and team discussions. **No code.** | `HBntory-communication/` |
| `main` | Code only (services, `docker-compose.yml`, `.gitignore`). **No `CLAUDE.md`, no `docs/`.** | `HBntory/` |

- Each member keeps both folders on their machine and connects **both** to the Claude session.
- Code work: create a feature branch **from `main`** in the code folder; merge into `main` only after team discussion.
- Documentation and discussions: commit directly to `Communication` in the communication folder.
- Never copy `CLAUDE.md` or `docs/` into a code branch, and never add code to `Communication`.
- If only one folder is connected, tell the member which folder is missing before working.
- **`main` rule:** nobody pushes to `main` directly. Code reaches `main` only through a Pull Request approved by **both** other members. Never help a member push or merge into `main` without that.
- Full setup steps and reasons (Arabic): `docs/meetings/2026-12-03-ar.md`. When a member asks how to work or what changed, explain from that file.

## At the start of every session
0. Remind the member to run `git pull` in **both** folders (`Communication` and their code branch) so they work on the latest version.
1. Read `docs/status.md` (current task, blockers, next step).
2. Read `docs/progress-log.md` (who did what, and when) and the latest file in `docs/meetings/`.
3. Read `docs/requirements/assignment.md` (official text, source of truth) and `docs/requirements/checklist.md` before planning or changing scope.
4. Ask the person which team member they are, and attribute work to them in the progress log.

## At the end of a session with meaningful progress
- Add a dated line to `docs/progress-log.md` (newest first) naming the member.
- Update `docs/status.md` if the task, blockers, decisions or next step changed.
- Suggest clear commit messages: documentation changes go to `Communication`; code changes go to the feature branch (then a Pull Request into `main`). Remind the member to push both.

## Answering "what did <member> do?"
Use `docs/progress-log.md` first, then `git log --author=<name>`. Say clearly when something is not recorded.

## Active task
See `docs/status.md` ("Current task" and "Next step").

## Rules
- The official assignment text is the source of truth. Separate explicit requirements from recommendations.
- Respond to team members in Arabic; keep code, identifiers and repository docs in English.
- Implementation follows `docs/mvp.md` (step order) and `docs/architecture.md`. Read the relevant decisions in `docs/decisions/` before writing code; do not contradict a recorded decision without asking the team.
- Work on a feature branch created from `main`, never directly on `main`; small commits with clear messages.
- Do not invent Product API endpoints or fields; check the official Product API repository.
- Never commit secrets. Configuration values (`.env`) are shared privately between team members, not stored in the repository (no `.env.example`, team decision 2026-12-03). The README must still list the required variable names without values (Task 7.3).
- Do not mark anything "Verified" without validation evidence.
