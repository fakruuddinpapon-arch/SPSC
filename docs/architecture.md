# SPSC ICMS — Architecture (through Phase 3)

## Architectural style

Modular monolith. Each business domain is a separate Django app under `apps/`:

| App | Scope | Planned phase |
| --- | --- | --- |
| `core` | Landing page, health check, shared utilities | Phase 1 |
| `accounts` | Custom user model, auth, roles, permissions | Phase 1 (model), Phase 3 (auth/RBAC) |
| `members` | Members, guardians, private documents | Phase 4 |
| `sports` | Sports, teams, training, matches, results | Phase 5 |
| `creativity` | Creative portfolios, submissions, workshops | Phase 6 |
| `culture` | Cultural events, performances, competitions | Phase 7 |
| `community` | Announcements, moderated communication, feedback | Phase 8 |
| `legacy` | Founder & club history, historical timeline | Phase 9 |
| `finance` | Fees, donations, expenses, double-entry ledger | Phase 10 |

No module is built ahead of its approved phase.

## Settings strategy

- `config.settings.base` — shared configuration and environment parsing.
- `config.settings.development` — `DEBUG=True`, SQLite, local/test hosts.
- `config.settings.production` — requires PostgreSQL, strong secret key and explicit `DJANGO_ALLOWED_HOSTS`; enables HTTPS redirect, secure cookies, HSTS, no-sniff, referrer policy and frame denial.
- `manage.py` defaults to development; `wsgi.py`/`asgi.py` default to production.

## Data protection baseline

- Secrets only via environment variables; `.env` is git-ignored.
- SQLite database files (`*.sqlite3`, `*.db`) are git-ignored.
- Private upload roots live under `data/media/` and `data/private/`, and `data/` is git-ignored.
- No public media serving route is configured.
- No real member or child data is used in code, fixtures or tests.

## Brand assets

Official logos, jersey design and the three historical photographs are not stored in the repository yet. Phase 2 uses clean SVG placeholders under `static/images/brand/placeholders/`. Real files with the same base name dropped into `static/images/brand/` automatically override the placeholders via the `{% brand_asset "name" %}` template tag (`apps/core/templatetags/brand.py`). Exact filenames and dimensions are listed in `static/images/brand/README.md`.

Originals of historical photographs must stay in protected storage (for example `data/private/legacy/originals/`, git-ignored) and outside Git. Only consent-approved, optimised display copies will be added for Phase 9.

## UI structure (Phase 2)

- `static/css/spsc.css` — shared design tokens and components (black, gold, cream, white).
- `static/css/public.css` — public header, homepage, legacy preview, footer.
- `static/css/junior.css` — child-friendly SPSC Junior shell.
- `static/css/management.css` + `static/js/management.js` — administrative shell with responsive off-canvas sidebar.
- `templates/junior/` — Junior shell (no admin/management links; large touch targets; simple English).
- `templates/management/` — Management shell (sidebar navigation, topbar, dashboard and section placeholders).
- `apps/core/ui_content.py` — placeholder shell copy and module phase labels (no real records).
- `apps/core/templatetags/brand.py` — brand asset resolver with placeholder fallback.

`static/css/base.css` from Phase 1 is retained but no longer loaded; it can be removed later with approval.

## Authentication & access control (Phase 3)

- **Model:** `apps.accounts.models.User` (custom user) with `role` choices from `Role` (`super_admin`, `president`, `general_secretary`, `treasurer`, `sports_secretary`, `cultural_secretary`, `coach`, `member`, `parent_guardian`). `create_superuser` defaults to `super_admin`. `role` is indexed.
- **Permission source of truth:** `apps/accounts/permissions.py` — `accessible_sections(user)`, `can_access_management(user)`, `can_access_section(user, section)`. Superusers get all sections; every other role gets the explicitly mapped least-privilege set. Members and Parents/Guardians get none.
- **Decorators:** `apps/accounts/decorators.py::management_required` redirects anonymous users to login (`?next=`) and raises `403` for signed-in users without management access. Junior views use Django's `login_required`.
- **Login/logout:** `apps/accounts/views.py::RateLimitedLoginView` (branded template `templates/accounts/login.html`, generic error messages, safe `next` redirect, 5 failed attempts per IP + username → 5-minute cache lockout). Logout is Django's POST-only `LogoutView`.
- **Context:** `apps/core/context_processors.py::experience` exposes `is_junior_user` so public templates hide management links from Junior-only users. Management views filter sidebar groups and dashboard cards through the permission helpers.
- **Session/cookie baseline:** 8-hour sessions, HttpOnly session cookie, `SameSite=Lax`, `X-Frame-Options: DENY`, nosniff, same-origin referrer policy; production adds HTTPS-only cookies, HSTS and SSL redirect.
- **Threat notes / deferred:** password reset and email verification are not built yet; login lockout uses the default per-process cache and needs a shared cache backend in multi-worker production; 403/404 pages use Django defaults until branded error templates are added; no audit log yet (planned with member/finance modules).

## Current endpoints

| Path | Purpose |
| --- | --- |
| `/` | Public branded homepage with legacy preview and shell entry points |
| `/accounts/login/` | Branded login with rate limiting |
| `/accounts/logout/` | POST-only logout |
| `/junior/` | SPSC Junior dashboard (signed in) |
| `/junior/<slug>/` | SPSC Junior section placeholder (404 for unknown slug) |
| `/management/` | SPSC Management dashboard (management roles, role-filtered) |
| `/management/<slug>/` | Management module placeholder (section permission required; 404 for unknown slug) |
| `/health/` | JSON health probe including database connectivity |
| `/admin/` | Django admin (secured: no credentials are seeded) |
