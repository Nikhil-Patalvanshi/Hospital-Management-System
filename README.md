# Hospital Management System (HMS)

A complete, beginner-friendly **Hospital Management System** built as a College Major Project using **Python Django (MVT architecture)**, **SQLite 3 (`db.sqlite3`)**, **HTML5**, **CSS3**, and **Vanilla JavaScript**.

> **Status:** All Phases (0–10) Complete | 37/37 Automated Tests Passing | Submission Ready

---

## Implemented Modules

1. **Authentication & Session Security** — Login, CSRF-protected POST logout, `@login_required` protection on every private page.
2. **Admin Dashboard** — Live SQLite statistics (`Total Patients`, `Total Doctors`, `Available Doctors`, `Total Appointments`, `Pending Appointments`, `Collected Revenue`, `Unpaid Bills`) and latest 5 appointments.
3. **Patient Management (CRUD + Search)** — Register, view, search (by ID, Name, Phone), edit, and safe delete (blocks silent deletion when linked Appointments or Bills exist).
4. **Doctor Management (CRUD + Search)** — Add, view, search (by ID, Name, Specialization, Phone, Email), edit, availability badges (`Available` / `Not Available`), and safe delete (blocks silent deletion when linked Appointments exist).
5. **Appointment Management (CRUD + Search & Filter)** — Book appointments selecting existing Patients and Doctors, manage statuses (`Pending`, `Confirmed`, `Completed`, `Cancelled`), search & filter, plus validation against past dates/times, unavailable doctors, and double-booking.
6. **Billing Management (CRUD + Search & Filter)** — Generate and edit patient bills with automatic `total_amount` calculation (`consultation_fee + other_charges`), live JavaScript total preview, and `Paid` / `Unpaid` tracking.
7. **Print Bill** — Clean printer-friendly medical invoice (`/bills/<id>/print/`) with `@media print` CSS and Vanilla JS `window.print()`.
8. **Basic Reports** — Live hospital summary reports (`/reports/`) covering Patient gender counts, Doctor availability & specialization breakdown, Appointment status counts, and Billing revenue with optional date-range filtering and print support.
9. **Responsive UI** — Custom CSS3 and Vanilla JavaScript supporting desktop and mobile drawer navigation.

---

## Technology Stack

* **Backend:** Python 3.13.14, Django 5.2.6 (Function-Based Views, Django Forms, Django ORM)
* **Database:** SQLite 3 (`db.sqlite3`)
* **Frontend:** HTML5, CSS3, Vanilla JavaScript (separate static files)

---

## Project Folder Structure

```text
HMS_Project/
├── .venv/                         # Local virtual environment (excluded from backups)
├── hms_project/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py                # Django settings (SQLite 3, templates, static, auth)
│   ├── urls.py                    # Root URL router
│   └── wsgi.py
├── management/
│   ├── migrations/
│   │   └── 0001_initial.py        # Initial schema for Patient, Doctor, Appointment, Bill
│   ├── admin.py                   # Django Admin registrations
│   ├── forms.py                   # PatientForm, DoctorForm, AppointmentForm, BillForm
│   ├── models.py                  # Patient, Doctor, Appointment, Bill models
│   ├── tests.py                   # 37 automated unit & integration tests
│   ├── urls.py                    # App URL patterns
│   └── views.py                   # Function-based views for all 9 modules
├── static/
│   ├── css/style.css              # Responsive dashboard, forms, badges & print styles
│   └── js/main.js                 # Sidebar toggle, password toggle, bill preview, print
├── templates/
│   ├── appointments/              # appointment_list, appointment_form, confirm_delete
│   ├── bills/                     # bill_list, bill_form, confirm_delete, bill_print
│   ├── doctors/                   # doctor_list, doctor_form, confirm_delete
│   ├── patients/                  # patient_list, patient_form, confirm_delete
│   ├── base.html                  # Shared sidebar, top navbar & alerts
│   ├── home.html                  # Admin Dashboard
│   ├── login.html                 # Login page
│   └── reports.html               # Hospital Reports page
├── db.sqlite3                     # SQLite 3 database
├── manage.py
├── requirements.txt               # Django==5.2.6
├── AGENTS.md
├── HANDOVER.md
├── NEXT_TASK.md
├── PROJECT_STATUS.md
├── README.md
├── VIVA_PREPARATION_GUIDE.md      # Complete college viva & demo guide
└── HMS_PROJECT_BACKUPS/
    ├── Complete_Project_Backup/   # Final clean submission ZIP
    ├── Database_Backups/
    ├── Milestone_Backups/         # Latest 3 milestone ZIPs
    └── Recovery_Instructions/
        └── RECOVERY_GUIDE.md
```

---

## How to Set Up and Run Locally (Windows PowerShell)

1. Open PowerShell inside `HMS_Project\`:
   ```powershell
   cd E:\TCS\LAST\accounting\HMS_Project
   ```
2. Create (if needed) and activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   *(On a new computer, first run `python -m venv .venv`, then activate it and run `pip install -r requirements.txt`.)*
3. Apply migrations (if starting with a fresh database):
   ```powershell
   python manage.py migrate
   ```
4. Create your own admin/staff account (first-time setup):
   ```powershell
   python manage.py createsuperuser
   ```
5. Run the automated test suite:
   ```powershell
   python manage.py check
   python manage.py test -v 2
   ```
6. Start the development server:
   ```powershell
   python manage.py runserver
   ```
7. Open **`http://127.0.0.1:8000/`** in your browser and sign in.

---

## Backup & Transfer Note

Backups are stored **locally only** in `HMS_PROJECT_BACKUPS/` (there is no automatic cloud sync). To move the project to another device, copy the submission ZIP from `HMS_PROJECT_BACKUPS/Complete_Project_Backup/` (and optionally a safe backup copy of `db.sqlite3`) via USB or personal cloud storage, then follow `HMS_PROJECT_BACKUPS/Recovery_Instructions/RECOVERY_GUIDE.md`.
