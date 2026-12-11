# Extra plans (optional ideas)

Rules:
- Nothing here is mandatory. These are attempted **only after every mandatory requirement is implemented and verified**.
- Each idea records who proposed it, why, and which requirement or decision it relates to.
- Status: Idea / Accepted for "if time allows" / Rejected / Done.

| # | Idea | Proposed by | Why | Related to | Status |
|---|---|---|---|---|---|
| 1 | Conversation memory in the client (follow-up questions such as "and its price?") | Abdullah | Better user experience | Q2; assignment says history is **not required** | Idea |
| 2 | Streaming answers (show the answer while it is generated) | Claude | Shorter perceived waiting | Q2 (would need WebSockets or streaming over HTTP) | Idea |
| 3 | Stock movement history table | Claude | Audit trail of add/remove operations | Q13; Task 1 warns against tables that only "seem realistic" | Idea |
| 4 | Visitor-selectable themes for the Client Web Interface (switch button; choice saved in the visitor's browser). Small version: several CSS themes on the same HTML page. Large version: different layouts (chat / search / cards) using the same AI endpoint | Abdullah | Customisable, memorable user experience for the demo | Task 6; assignment: "Visual polish is not the priority" — only after all mandatory work is verified. Start with the small version | Idea |
| 5 | Admin can add branches (page `/admin/branches`: list + create; name is `UNIQUE`, clear message for a duplicate) | Abdullah | Live demo: admin adds a branch, assigns a user, the user sees the new branch | Assignment admin scope lists users only; branches come from `init_db.py` ("at least two branches"); 2026-12-03 note: branches are fixed. Needs team agreement | Done 2026-12-11 on `feature/auth-core` (team to confirm before merge) |
| 6 | Strong password policy when the admin creates a user or changes a password (rules to agree: minimum length, maybe a list of common passwords to reject; length matters more than forced symbol rules) | Abdullah | Better security; easy to explain in the presentation | Task 2 (hashing is mandatory, a password policy is not) | Done 2026-12-11 on `feature/auth-core` (team to confirm before merge) |
| 7 | When the admin changes a password, reject a new password equal to the current one (check with `verify_password(user.password_hash, new_password)`) | Abdullah | Clear feedback; avoids a "change" that changes nothing | A3 (change password) | Done 2026-12-11 on `feature/auth-core` (team to confirm before merge) |
| 8 | "Show password" toggle on password fields (login, new user, edit user) | Abdullah | Users can check what they typed | Task 3.4 (Backoffice interface); small JavaScript in `base.html` | Done 2026-12-11 on `feature/auth-core` as a checkbox; a button inside the field is planned with the frontend plan |
