# AGENTS.md — Hospital Management System (HMS)

This file tells any AI coding assistant (or new Antigravity session) how to continue working on this project safely.

## 1. Session Recovery Protocol (Read First)
Whenever a new session starts, read these 4 files in order before writing any code:
1. `AGENTS.md`
2. `PROJECT_STATUS.md`
3. `HANDOVER.md`
4. `NEXT_TASK.md`

Then inspect the existing source code inside `HMS_Project/` and the latest backup in `HMS_PROJECT_BACKUPS/Milestone_Backups/`. Never recreate the project from scratch if existing code is usable. Continue from the exact point where development stopped.

## 2. Project Location Note
This project lives inside `E:\TCS\LAST\accounting\HMS_Project\` so it stays completely separate from the pre-existing `accounting_project` files in the parent folder. Do not modify or delete the parent `accounting_project` files.
- Django project package: `hms_project/` (`settings.py`, `urls.py`, `wsgi.py`, `asgi.py`)
- Main Django app: `management/` (`views.py`, `urls.py`, `models.py`, `forms.py`, `admin.py`, `tests.py`)
- Shared directories: `templates/` (`base.html`, `login.html`, `home.html`, `reports.html`, `patients/`, `doctors/`, `appointments/`, `bills/`), `static/` (`css/style.css`, `js/main.js`), `.venv/`, `db.sqlite3`
- Final viva & submission docs: `README.md`, `VIVA_PREPARATION_GUIDE.md`

## 3. Fixed Technology Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (separate files; no React, Angular, Node.js, Tailwind, or jQuery)
- **Backend:** Python Django (Function-Based Views only; Django MVT architecture)
- **Database:** SQLite 3 (`db.sqlite3`, built into Python; use Django ORM for all database operations — no PostgreSQL setup or database password needed)
- **OS / Shell:** Windows / PowerShell

## 4. Coding Style & Beginner / Viva Rules
- Keep code simple, readable, and well-commented for a college major project viva.
- Use Django function-based views (FBVs), Django forms, Django templates, and Django ORM (no raw SQL).
- Use CSRF protection (`{% csrf_token %}`), input validation, and Django `messages` for feedback.
- Never use fake buttons or hardcoded dashboard statistics.
- Explain every created/modified file, its purpose, database flow, and viva Q&A after each phase/module.

## 5. Phase-by-Phase Development Rules
1. Work on **one phase at a time**.
2. Do not skip phases or generate future modules early.
3. Run and test the app before ending a phase.
4. Keep the app runnable after every major phase.
5. After every phase:
   - Update `PROJECT_STATUS.md`, `HANDOVER.md`, and `NEXT_TASK.md`.
   - Create a milestone ZIP backup in `HMS_PROJECT_BACKUPS/Milestone_Backups/` (keep only the latest 3 milestone backups).
   - Never include passwords, `SECRET_KEY`, `.env` files, or sensitive credentials in backups.
   - Wait for user approval before starting the next phase.
