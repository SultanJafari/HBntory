# Project status

**Current task:** 0. Architecture and Planning — In progress
**Last updated:** 2026-12-01

## Task 0 deliverables
| Deliverable | Status |
|---|---|
| Architecture document | Not started |
| Initial service diagram | Not started |
| Communication decision record | Implemented, unverified — D1–D4 decided ([communication.md](decisions/communication.md)) |
| MVP definition | Not started |

## Blockers / missing inputs
- Q8: Mohammed asks the mentors whether Holberton provides an AI provider or key (Gemini trial meanwhile).
- Q10: confirm Docker Desktop is installed for all three members.
- Q18 password hashing: Argon2id proposed, team confirmation pending (DD14).
- None other. Product API reviewed: see [external-product-api.md](external-product-api.md).

## Open decisions
1. Backoffice: REST + HTML/CSS/JS **or** Server-Side Rendering — recommendation: SSR. Abdullah understands both options; team discussion postponed to the next meeting. See [decisions/communication.md](decisions/communication.md).
2. Client Web Interface: REST **or** WebSockets.
3. How the AI Query Service invokes MCP tools.
4. Stock access for the AI: extend our MCP server **or** third-party database MCP (e.g. MCP Toolbox for Databases).
5. All remaining decisions from Tasks 1–8 are listed in [decisions/team-questionnaire-ar.md](decisions/team-questionnaire-ar.md) (26 questions).

## Notes
- Full official text (intro + tasks 0–8) saved in [requirements/assignment.md](requirements/assignment.md).
- Task 5.3 adds a third stock-access option (controlled internal API); D4 now has three options.
- Requirements checklist still covers intro + Task 0 only; extend it with Tasks 1–8 self-validation items.

## Next step
Latest meeting summary and next-day plan (Arabic): [meetings/2026-12-01-ar.md](meetings/2026-12-01-ar.md)

1. Finish Task 0 deliverables: architecture document + service diagram (Sultan drives), MVP definition (Mohammed drives), review of the communication decision record (Sultan).
2. ~~Decide questionnaire Part B~~ — done (DD7–DD12).
3. Foundation session together (Task 1), then the team discusses and confirms the implementation split in `plan.md`.
