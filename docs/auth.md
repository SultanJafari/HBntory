# Backoffice authentication and authorization

**Owner:** Abdullah · **Code:** `feature/auth-core` (`backoffice/`) · **Last updated:** 2026-12-09
**Decisions:** DD13 (session-based authentication), DD14 (Argon2id), D1 (Server-Side Rendering), DD8 (one `users` table with a role)
**Assignment:** Task 2 (Authentication and Authorization) and Task 3.2 (Admin User Management)

## 1. Overview

| Piece | File | What it does |
|---|---|---|
| Password hashing | `services/security.py` | `hash_password()` and `verify_password()` with Argon2id |
| Login and logout | `auth/routes.py` | `/login` (GET form, POST check), `/logout` (POST only), `/` (home) |
| Current user | `auth/guards.py` | `load_current_user()` runs before every request and sets `g.current_user` |
| Route protection | `auth/guards.py` | `@login_required`, `@role_required("admin")`, `@role_required("user")` |
| CSRF protection | `app.py` | `CSRFProtect(app)` (Flask-WTF); every POST form carries `csrf_token` |
| Admin user management | `admin/routes.py` | list, create, edit (password and branch), soft delete |
| Tests | `tests/test_auth.py` | 12 pytest tests for the scenarios below |

## 2. Authentication: session-based (DD13)

### Why a session and not a token (JWT)
- The Backoffice is Server-Side Rendered (D1): the browser receives finished HTML pages, so there is no JavaScript client that would store and send a token.
- A session cookie is sent by the browser automatically, and Flask supports it out of the box.
- Logging a user out or blocking a deleted user takes effect immediately, because the server checks the database on every request (see 2.3). A JWT stays valid until it expires unless extra revocation logic is built.
- Trade-off: forms need CSRF protection, because the browser sends the cookie automatically (section 5).

### 2.1 Login flow (`POST /login`)
1. Read `username` and `password` from the form.
2. Load the user by username from the `users` table.
3. Reject the login if **any** of these is true, checked in this order:
   `user is None` → `user.is_deleted` → `not verify_password(user.password_hash, password)`.
   The order matters: `or` stops at the first true condition, so a missing user never reaches `user.is_deleted`.
4. On rejection, show the same message for every case: **"Invalid username or password"**. A different message per case would tell an attacker which usernames exist.
5. On success: `session.clear()`, then `session["user_id"] = user.id`, then redirect (302) to the home page. Clearing first drops any old session data.

### 2.2 What the session stores
Only `user_id`. The role, branch and deleted flag are **not** stored in the session: they can change while the user is logged in (the admin changes the branch or soft-deletes the user), and the cookie would keep the old values.

The session lives in a cookie signed with `SECRET_KEY` (from `.env`, never committed). If the user edits the cookie, the signature no longer matches and Flask ignores it. The app refuses to start without `SECRET_KEY` (`os.environ["SECRET_KEY"]`, fail fast).

### 2.3 Current user on every request (`load_current_user`)
Before every request:
1. Read `user_id` from the session. None → `g.current_user = None` (anonymous).
2. Load that user from the database (with the branch).
3. If the user no longer exists or `is_deleted` is true → `session.clear()` and treat the request as anonymous.
4. Otherwise → `g.current_user = user`.

Result: a soft-deleted user is logged out on their next request, and a branch change applies immediately.

### 2.4 Logout
`POST /logout` clears the session and redirects to `/login`. It is POST-only (with CSRF token) so another site cannot log a user out with a link or an image.

## 3. Password storage: Argon2id (DD14)

### 3.1 Mechanism
Library `argon2-cffi`, `PasswordHasher` with its default parameters. Plain-text passwords are never stored; the `users.password_hash` column stores the full Argon2id string.

### 3.2 How a password is hashed
`hash_password(password)` calls `PasswordHasher().hash(password)`:
1. Generates a new random **salt** for this password.
2. Runs Argon2id with the salt and the cost parameters (memory, iterations, parallelism).
3. Returns one string that contains everything needed to verify later:

```
$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>
   type   version  cost params  salt   result
```
Because the salt is random, hashing the same password twice gives two different strings.

### 3.3 How verification works
`verify_password(password_hash, password)`:
1. `PasswordHasher().verify(password_hash, password)` reads the salt and parameters from the stored string.
2. It hashes the typed password with the same salt and parameters and compares the two results.
3. Match → returns `True`. No match → the library raises `VerifyMismatchError`; our function catches it and returns `False`, so the login page shows a message instead of crashing.

### 3.4 Why plain-text and plain SHA256 are not acceptable
- **Plain text:** anyone who reads the database (a leak, a backup, a developer) sees every password, and people reuse passwords on other sites.
- **Plain SHA256** is a general-purpose hash designed to be **fast**. An attacker who steals the hashes can try billions of guesses per second on a GPU.
- **No salt in plain SHA256:** the same password always gives the same hash, so precomputed tables (rainbow tables) work, and users with the same password are visible at once.
- **Argon2id** is designed for passwords: it is deliberately **slow** and **memory-hard** (each guess needs a lot of memory, which makes GPU and hardware attacks expensive), and it uses a random salt per password. It won the Password Hashing Competition and is the variant recommended for password storage.

## 4. Authorization (enforced in the backend)

### 4.1 Rules
| Rule (assignment) | How it is enforced |
|---|---|
| Anonymous users cannot use the Backoffice | `@login_required` / `@role_required` redirect to `/login` |
| Common users cannot manage users | Every admin route has `@role_required("admin")` → 403 Forbidden |
| Admin cannot manage stock | Stock routes use `@role_required("user")` → 403 for the admin (Stock track, see section 7) |
| Common users operate only on their branch | Stock routes take the branch from `g.current_user.branch_id`, **never** from the form (Stock track) |
| Only one admin | Admin pages create users with `role="user"` only; the database constraint `ck_users_branch_by_role` keeps admin without a branch and users with one |
| The admin account cannot be edited or deleted from the pages | `get_common_user()` returns 404 for the admin, unknown users and deleted users |

### 4.2 Not only hidden buttons
The templates hide links (for example "Manage users" only for the admin, Edit/Delete only for active common users), but this is only for convenience. Every rule is checked again in the route, so typing a URL by hand gives 403 or 404. The tests in section 6 call the URLs directly to prove it.

### 4.3 How the decorators work
- `login_required(view)` wraps the view: if `g.current_user` is `None`, redirect to `/login`; otherwise run the view.
- `role_required(role)` does the same, then compares `g.current_user.role` with the required role and calls `abort(403)` if they differ.

## 5. CSRF protection
Because the browser sends the session cookie automatically, a malicious site could submit a hidden form to the Backoffice in the name of a logged-in admin (for example, a delete request). `CSRFProtect(app)` rejects every POST without a valid token (400 Bad Request). Every form includes:
```html
<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
```
The token is tied to the session and signed with `SECRET_KEY`; another site cannot read it.

## 6. Admin user management (Task 3.2)
| Operation | Route | Notes |
|---|---|---|
| List users | `GET /admin/users` | Username, role, branch, status (Active / Deleted) |
| Create common user | `GET/POST /admin/users/new` | Username and password required; branch must exist; password hashed; duplicate username → "Username already exists" (`UNIQUE` constraint, `IntegrityError` caught) |
| Change password and branch | `GET/POST /admin/users/<id>/edit` | Empty password keeps the current one; branch must exist |
| Soft delete | `POST /admin/users/<id>/delete` | Sets `is_deleted = True`; the row stays; **stock rows are not touched**; the user cannot log in and is logged out on the next request |

## 7. Contract for the other tracks
```python
from flask import g
from auth.guards import login_required, role_required

@stock.route("/stock")
@role_required("user")
def list_stock():
    branch_id = g.current_user.branch_id
```
- `g.current_user`: `id`, `username`, `role`, `branch_id`, `branch` (with `branch.name`); `None` when anonymous.
- Templates extend `base.html` (logout button and flash messages included).
- Every POST form needs the `csrf_token` hidden field.
- `SECRET_KEY` must be set in `.env`.

## 8. Self validation evidence (Task 2)
Run inside `backoffice/`: `python -m pytest tests/test_auth.py -v` (12 passed on 2026-12-09).

| Self validation item | Evidence |
|---|---|
| I implemented authentication for Backoffice users | `test_valid_login_redirects_home` |
| I reject invalid credentials during login | `test_wrong_password_is_rejected`, `test_unknown_user_is_rejected` |
| I reject login attempts from soft-deleted users | `test_soft_deleted_user_cannot_log_in`, `test_user_deleted_while_logged_in_is_logged_out` |
| I store passwords using a secure password hashing mechanism | `test_password_is_stored_hashed` (Argon2id string) |
| I can explain why plain-text passwords and plain SHA256 are not acceptable | Section 3.4 |
| I enforce authorization rules in backend logic and not only in the user interface | `test_anonymous_is_redirected_to_login`, `test_common_user_cannot_open_admin_pages` (URLs called directly) |
| I prevent common users from accessing admin functionality | `test_common_user_cannot_open_admin_pages` |
| I prevent the admin user from performing stock operations | Pending: stock routes are on `feature/stock-service`; add a test once they use `@role_required("user")` |

## 9. Known limitations (not required by the assignment)
- No limit on failed login attempts (no rate limiting or lockout).
- No password policy (length rules); proposed as extra idea 6 in `extra-plans.md`.
- The session cookie is not marked `Secure`, because the project runs over plain HTTP locally (TLS is not required).
- A soft-deleted user's username cannot be reused, because `username` is `UNIQUE` for all rows.
- Deleted users cannot be restored from the pages.
