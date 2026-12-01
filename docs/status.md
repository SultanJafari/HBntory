# Project status

**Current task:** 0. Architecture and Planning — In progress
**Last updated:** 2026-12-01

## Task 0 deliverables
| Deliverable | Status |
|---|---|
| Architecture document | Not started |
| Initial service diagram | Not started |
| Communication decision record | In progress — D1–D4 options documented, team decisions pending |
| MVP definition | Not started |

## Blockers / missing inputs
- None. Product API reviewed: see [external-product-api.md](external-product-api.md).

## Open decisions
1. Backoffice: REST + HTML/CSS/JS **or** Server-Side Rendering — recommendation: SSR. Abdullah understands both options; team discussion postponed to the next meeting. See [decisions/communication.md](decisions/communication.md).
2. Client Web Interface: REST **or** WebSockets.
3. How the AI Query Service invokes MCP tools.
4. Stock access for the AI: extend our MCP server **or** third-party database MCP (e.g. MCP Toolbox for Databases).
5. All remaining decisions from Tasks 1–8 are listed in [decisions/team-questionnaire-ar.md](decisions/team-questionnaire-ar.md) (26 questions).

## Notes
- Full official text (intro + tasks 0–8) saved in [requirements/assignment.md](requirements/assignment.md).
- Task 5.3 adds a third stock-access option (controlled internal API); D4 in communication.md now lists all three.
- Requirements checklist still covers intro + Task 0 only; extend it with Tasks 1–8 self-validation items.

## Next step
Team fills in [decisions/team-questionnaire-ar.md](decisions/team-questionnaire-ar.md) at the next meeting; then we record the decisions and write the architecture document.
