## Copilot instructions for AnaApp_BE_Django

Purpose: quick, actionable guidance for AI coding agents to make targeted code changes in this Django backend.

High-level architecture
- Django project root: `AnaApp_BE_Django/` (contains `manage.py` and Django settings).
- Apps: `accounts`, `core`, `voting` (registered in `AnaApp_BE_Django/AnaApp_BE_Django/settings.py`).
- URL routing: top-level routes are wired in `AnaApp_BE_Django/AnaApp_BE_Django/urls.py`:
  - `accounts/` -> `accounts.urls`
  - `voting/` -> `voting.urls`
  - `` (root) -> `core.urls`
- Templates: common templates live under `BASE_DIR / "templates"` and app templates under `templates/<app>/` (examples: `templates/accounts/login.html`, `templates/core/home.html`).

Key patterns and conventions (refer to these files when making changes)
- Authentication: uses Django's built-in auth. `accounts.forms.RegisterForm` is a `UserCreationForm` (see `accounts/forms.py`).
- UserProfile: a OneToOne `UserProfile` model lives in `accounts/models.py` and is accessed as `request.user.profile` (related_name='profile'). Code creates a profile on-demand in `core.views.home`:
  - Example: `profile = request.user.profile` with a fallback `UserProfile.objects.create(user=request.user)`.
- Redirects and names: login/logout redirect targets use named URL patterns like `core:home`. Settings control default post-login redirect via `LOGIN_REDIRECT_URL = 'core:home'`.
- DecimalFields: `UserProfile` fields (capital, ascent, access) use `DecimalField` rather than integers — preserve decimal semantics when manipulating values.
- Voting app: simple `Poll` and `Choice` models live in `voting/models.py`. Voting data is stored in the database (SQLite by default).

Developer workflows (commands — Windows PowerShell)
- Create + activate venv (recommended):
  - python -m venv .venv
  - .\.venv\Scripts\Activate.ps1
- Install Django (project indicates Django 5.2 in settings header) and dependencies:
  - pip install "Django==5.2"
- Run dev server and common management commands:
  - python manage.py migrate
  - python manage.py createsuperuser
  - python manage.py runserver
  - python manage.py test

Project-specific gotchas and notes for code edits
- Templates: views often render templates by name (e.g. `render(request, 'core/home.html', {...})`). If adding template context keys, update the corresponding templates under `templates/`.
- Missing view binding: `core/urls.py` registers `create_concept` but `core/views.py` currently doesn't define it — check before touching that URL to avoid breaking imports.
- DB: default uses SQLite `db.sqlite3` at project root. For data migrations, use `makemigrations` -> `migrate`.
- Tests: each app has a `tests.py` placeholder. Add focused unit tests (views/models) near the change.

How to make safe, minimal changes
- Small feature: change view logic in an app — update the view, add/modify its template, and add a unit test in `<app>/tests.py`.
- Migration workflow: if models change, add `python manage.py makemigrations <app>` then `migrate`. Commit generated migration files in `app/migrations/`.

Where to look for additional context
- Settings: `AnaApp_BE_Django/AnaApp_BE_Django/settings.py` (INSTALLED_APPS, TEMPLATES, LOGIN_REDIRECT_URL).
- URL wiring: `AnaApp_BE_Django/AnaApp_BE_Django/urls.py`, and each app's `urls.py` (accounts/core/voting).
- App entry points: `accounts/views.py`, `core/views.py`, `voting/models.py` show common patterns used across the project.

If you are unsure
- Prefer non-breaking edits: add feature flags or new URL paths instead of changing existing named routes.
- Run `python manage.py test` and `python manage.py runserver` locally before opening a PR.

Feedback request: If any section is unclear or you'd like the file to include additional examples (e.g., common PR checklist or code style rules), tell me which areas to expand.
