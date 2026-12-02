# Instructions for Claude sessions in this repository

Project: HBNTORY — multi-branch retail inventory system (Holberton team project).
Team: Abdullah Almuqbali, Mohammed Alzouman, Sultan Jaafari.

## At the start of every session
0. Remind the member to run `git pull` so they work on the latest version.
1. Read `docs/status.md` (current task, blockers, next step).
2. Read `docs/progress-log.md` (who did what, and when) and the latest file in `docs/meetings/`.
3. Read `docs/requirements/assignment.md` (official text, source of truth) and `docs/requirements/checklist.md` before planning or changing scope.
4. Ask the person which team member they are, and attribute work to them in the progress log.

## At the end of a session with meaningful progress
- Add a dated line to `docs/progress-log.md` (newest first) naming the member.
- Update `docs/status.md` if the task, blockers, decisions or next step changed.
- Suggest a clear commit message and remind the member to push their branch and open a Pull Request.

## Answering "what did <member> do?"
Use `docs/progress-log.md` first, then `git log --author=<name>`. Say clearly when something is not recorded.

## Active task
See `docs/status.md` ("Current task" and "Next step").

## Rules
- The official assignment text is the source of truth. Separate explicit requirements from recommendations.
- Respond to team members in Arabic; keep code, identifiers and repository docs in English.
- Implementation follows `docs/mvp.md` (step order) and `docs/architecture.md`. Read the relevant decisions in `docs/decisions/` before writing code; do not contradict a recorded decision without asking the team.
- Work on a feature branch, never directly on `main`; small commits with clear messages.
- Do not invent Product API endpoints or fields; check the official Product API repository.
- Never commit secrets. Configuration values (`.env`) are shared privately between team members, not stored in the repository (no `.env.example`, team decision 2026-12-03). The README must still list the required variable names without values (Task 7.3).
- Do not mark anything "Verified" without validation evidence.
