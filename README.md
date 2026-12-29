# SPSC Integrated Club Management System

Star Private Sporting Club (SPSC) — Austagram, Kishoreganj, Bangladesh.

Internal management platform for sports, creativity, culture and community programmes, with a simple junior experience and a separate management dashboard. Development follows the phased roadmap; **Phase 1 (Project Foundation)**, **Phase 2 (Brand Identity & UI shells)**, **Phase 3 (Authentication & Security)** and **Phase 4 (Member Management)** are complete. The **Phase 9 Founder & Legacy** heritage module is planned, not yet built.

## Routes

| Route | Access | Description |
| --- | --- | --- |
| `/` | Public | Branded homepage — brand identity, pillars, legacy preview, shell links |
| `/accounts/login/` | Public | Branded login (rate-limited, CSRF-protected) |
| `/accounts/logout/` | POST only | Ends the session and returns to the homepage |
| `/junior/` | Signed in | SPSC Junior dashboard — six large child-friendly tiles |
| `/junior/<section>/` | Signed in | Junior placeholders (`sports`, `activities`, `achievements`, `schedule`, `news`); `/junior/profile/` is the real own-profile view |
| `/junior/children/<id>/` | Parent / Guardian | Linked child's profile (guardians only see children linked to them) |
| `/management/` | Management role | SPSC Management dashboard — sidebar, topbar, summary cards, module cards filtered by role |
| `/management/members/` | Management role + Members capability | Member directory (search, filters, summary stats) |
| `/management/members/new/` | Manage Members | Create a member profile (starts Pending, membership ID auto-assigned) |
| `/management/members/<id>/` | View Members | Member profile — capability-gated sensitive details, guardians, emergency contacts, consents, private documents, audit log |
| `/management/members/<id>/...` | Capability | Edit, status change, guardian add/edit/unlink, emergency contact add/remove, consent record, document upload/download/verify/delete, audit log |
| `/management/<section>/` | Management role + section permission | Management sections (`sports`, `cultural`, `community`, `events`, `attendance`, `finance`, `reports`, `settings` remain Phase 5+ placeholders) |
| `/health/` | Public | JSON health probe |

## Roles and section access (Phase 3)

Roles live on the custom `accounts.User` model (`role`). Section permissions are defined in `apps/accounts/permissions.py`; change them there once the club formally approves its permission matrix.

| Role | Management sections |
| --- | --- |
| Super Administrator | All 10 sections |
| President | All except Settings |
| General Secretary | Dashboard, Members, Community, Events, Attendance, Reports |
| Treasurer | Dashboard, Finance, Reports |
| Sports Secretary | Dashboard, Members, Sports, Events, Attendance, Reports |
| Cultural Secretary | Dashboard, Members, Cultural, Community, Events, Attendance, Reports |
| Coach | Dashboard, Sports, Attendance |
| Member | No management access — Junior only |
| Parent / Guardian | No management access — Junior only |

- Anonymous visitors to `/junior/` or `/management/` are redirected to `/accounts/login/?next=...`.
- Signed-in Members and Parents/Guardians get `403` on management URLs, never see management links in the public header/footer/homepage, and land on `/junior/` after login.
- Management roles land on `/management/`; the sidebar and dashboard cards only show sections their role can open.
- Failed logins are rate-limited (5 attempts per IP + username for 5 minutes, Django cache based).
- Logout is POST-only and CSRF-protected. All forms include CSRF tokens.
- Passwords are hashed with Django's default PBKDF2 hasher and validated by the configured password validators. No account credentials are seeded.

Brand assets are resolved by the `{% brand_asset "name" %}` template tag: drop an
official file into `static/images/brand/` and it automatically replaces the SVG
placeholder in `static/images/brand/placeholders/`. Required filenames and
dimensions are documented in `static/images/brand/README.md`.

## Member Management (Phase 4)

- **Data model** (`apps/members/models.py`): `Member`, `Guardian`, `MemberGuardian`, `GuardianConsent`, `EmergencyContact`, `MemberDocument`, `MemberAuditEvent`. Membership IDs are generated as `SPSC-YYYY-NNNNN`. All test records are synthetic.
- **Least privilege** (`apps/members/permissions.py`): Super Administrator, President and General Secretary can manage members, guardians, consents and documents; President and General Secretary cannot delete documents (Super Administrator only). Sports and Cultural Secretaries have read-only member/guardian directory access; Treasurers, Coaches, Members and Parents/Guardians have no Members management capabilities.
- **Status lifecycle** (`apps/members/services/members.py`): corrections go through `change_status` and are audited; activating a minor requires a joining date, a linked guardian, current guardian consent for `membership`, and an emergency contact. Active members cannot be edited into a state missing those safeguards.
- **Guardians and consents**: the first linked guardian becomes primary; consent history is append-only, with one current decision per member/scope, and only consent from a currently linked guardian counts.
- **Private documents**: validated for extension, size (max 5 MB) and file signature, stored under the private `PRIVATE_MEDIA_ROOT` (no public URL) with randomised filenames; downloads are streamed only through a capability-checked view and every download is audited.
- **Bilingual UI**: all Member Management screens and forms are available in English and Bengali (`apps/core/translations/`), with a language switch in the header.
- **SPSC Junior isolation**: Members see only their own linked profile, Parents/Guardians see only linked children, and management staff see a staff notice instead of Junior profile data.
- **Audit trail**: member creation, profile updates, status changes, guardian/emergency changes, consents and document access are recorded in the append-only `MemberAuditEvent` log.

## Stack

- Python 3.15 + Django 6.1
- SQLite for local development, PostgreSQL-ready for production
- Server-rendered HTML/CSS/JS (mobile-first)
- `python-dotenv` for local environment configuration

## Local setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set DJANGO_SECRET_KEY (see comment at the top of .env.example)
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8765/ (or the default 8000) and `/health/` for the health check.

Generate a development key:

```powershell
.\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Tests

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test --settings=config.settings.test
```

`config.settings.test` uses a fast password hasher and in-memory cache for local test runs only.

## Project layout

```text
config/                 Project settings
  settings/base.py      Shared settings, env loading, database selection
  settings/development.py  Local development (DEBUG=True, SQLite)
  settings/production.py   Production hardening (PostgreSQL, HTTPS, HSTS)
apps/
  core/                 Homepage, /health/, Junior & Management shells, brand tag, i18n, private storage
  accounts/             Custom User + roles, permissions, login/logout, rate limit
  members/              Phase 4 Member Management: models, services, forms, views, admin, tests
templates/              Shared templates (public, junior, management, accounts)
static/                 Project static assets (CSS, JS, brand placeholders)
docs/                   Engineering documentation
data/                   Private uploads and runtime data (git-ignored)
```

## Configuration

All secrets come from environment variables (`.env` locally). `.env` is never committed. Key variables:

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Required Django secret key |
| `DJANGO_DEBUG` | `True` only in development |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hostnames |
| `DB_ENGINE` | `sqlite` (dev) or `postgres` (production) |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL connection |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | HTTPS origin(s) for production |

For production, also install `requirements-postgres.txt` and run with `config.settings.production`.

## Security notes

- Never commit `.env`, sqlite databases, uploaded documents, or member data.
- Private media paths (`data/media/`, `data/private/`) are git-ignored and must never be served through public URLs.
- All test records use fictional data only.
- Create the first administrator yourself (never commit credentials):

  ```powershell
  .\.venv\Scripts\python.exe manage.py createsuperuser
  ```

- Management permissions are least-privilege by default (`apps/accounts/permissions.py`).
- The login rate limiter uses Django's configured cache. For multi-worker production, configure a shared cache backend (for example Redis or the database cache) so limits apply across processes.
- Planning/architecture docs: see `docs/architecture.md`.
