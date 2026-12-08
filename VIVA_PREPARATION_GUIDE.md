# VIVA PREPARATION GUIDE — Hospital Management System (HMS)

This guide covers everything you need to explain and demonstrate your **Hospital Management System (HMS)** confidently during your college major project viva.

---

## 1. Project Introduction
The **Hospital Management System (HMS)** is a web-based application developed using **Python Django** and **SQLite 3** to digitize and streamline daily hospital operations. It replaces manual paper registers and disconnected spreadsheets with a centralized, authenticated portal where hospital staff can manage patients, doctors, appointments, billing, invoices, and summary reports in real time.

## 2. Problem Statement
Small and mid-sized clinics often rely on manual registers or scattered files to record patient registrations, doctor schedules, appointment bookings, and billing receipts. This leads to:
- Slow searching of old patient records.
- Double-booking or scheduling appointments with unavailable doctors.
- Manual calculation mistakes in patient bills.
- Difficulty generating quick daily or department-wise summary reports.
- Risk of unauthorized access or accidental deletion of medical/billing history.

## 3. Project Objectives
1. Provide secure session-based authentication so only authorized staff can access hospital records.
2. Maintain accurate digital records for Patients, Doctors, Appointments, and Bills in a relational database (`db.sqlite3`).
3. Prevent scheduling errors using server-side validation (past dates, unavailable doctors, double-booking).
4. Automate bill total calculation (`consultation_fee + other_charges`) and provide clean printable invoices.
5. Display live, database-driven dashboard metrics and filterable summary reports with zero hardcoded values.
6. Build a clean, responsive UI using HTML5, CSS3, and Vanilla JavaScript without heavy frontend frameworks.

## 4. Technology Stack Explanation
- **Frontend:** HTML5 (semantic structure & Django template inheritance), CSS3 (Flexbox, Grid, media queries, `@media print`), Vanilla JavaScript (mobile menu toggle, password show/hide, live bill total preview, `window.print()`).
- **Backend:** Python 3.13 + Django 5.2.6 using **Function-Based Views (FBVs)**, Django Forms (`ModelForm`), Django ORM, and built-in authentication & CSRF security.
- **Database:** SQLite 3 (`db.sqlite3`), built directly into Python and managed through Django Migrations.

## 5. System Architecture (Django MVT)
Django follows the **MVT (Model – View – Template)** pattern:
1. **Browser Request:** User clicks a link or submits a form (e.g., `/patients/add/`).
2. **URL Dispatcher (`urls.py`):** Matches the URL path to a Python function in `views.py`.
3. **View (`views.py`):** Checks authentication (`@login_required`), validates form data (`forms.py`), queries or updates the database via the **Model**, and prepares context data.
4. **Model (`models.py`):** Defines database tables (`Patient`, `Doctor`, `Appointment`, `Bill`) and handles ORM SQL operations in `db.sqlite3`.
5. **Template (`templates/*.html`):** Renders dynamic HTML using `{% extends 'base.html' %}`, `{{ variable }}`, and `{% for %}` tags and returns the response to the browser.

## 6. Database Schema Explanation
Our database contains 4 custom tables in `db.sqlite3` (plus Django's built-in `auth_user` and `django_session` tables):
1. **`Patient` (`management_patient`):**
   - `patient_id` (AutoField, Primary Key)
   - `full_name`, `age` (`0–130`), `gender` (`Male`/`Female`/`Other`), `phone`, `address`, `registration_date` (auto date)
2. **`Doctor` (`management_doctor`):**
   - `doctor_id` (AutoField, Primary Key)
   - `full_name`, `specialization`, `phone`, `email` (unique), `availability` (`Available`/`Not Available`)
3. **`Appointment` (`management_appointment`):**
   - `appointment_id` (AutoField, Primary Key)
   - `patient` (ForeignKey → `Patient`, `related_name='appointments'`)
   - `doctor` (ForeignKey → `Doctor`, `related_name='appointments'`)
   - `appointment_date`, `appointment_time`, `reason`, `status` (`Pending`/`Confirmed`/`Completed`/`Cancelled`)
4. **`Bill` (`management_bill`):**
   - `bill_id` (AutoField, Primary Key)
   - `patient` (ForeignKey → `Patient`, `related_name='bills'`)
   - `consultation_fee`, `other_charges`, `total_amount` (`editable=False`, auto-calculated in `save()`), `payment_status` (`Paid`/`Unpaid`), `bill_date` (auto date)

## 7. Module-Wise Working Explanation
1. **Authentication & Layout:** `login_view` verifies credentials via `authenticate()` + `login()`; `logout_view` uses CSRF-protected `POST` logout; `base.html` provides a common sidebar and top navbar across all pages.
2. **Admin Dashboard:** `home()` runs live ORM `count()`, `aggregate(Sum())`, and `select_related('patient', 'doctor').order_by('-appointment_date', '-appointment_time')[:5]` queries.
3. **Patient Management:** CRUD + search by ID/Name/Phone (`Q` + `icontains`). `patient_delete` blocks deletion if linked Appointments or Bills exist.
4. **Doctor Management:** CRUD + search by ID/Name/Specialization/Phone/Email, with availability badges. `doctor_delete` blocks deletion if linked Appointments exist.
5. **Appointment Management:** Links existing Patients & Doctors; filters by text and status; validates past dates/times, unavailable doctors, and doctor double-booking.
6. **Billing Management:** Links to a Patient; validates non-negative fees; Vanilla JS shows live total preview while `Bill.save()` computes `total_amount` on the server.
7. **Print Bill:** `bill_print` renders a formatted invoice; `@media print` hides sidebar/navbar/buttons when printing via `window.print()`.
8. **Reports:** `reports_view` aggregates Patient gender counts, Doctor availability & specialization counts (`Count`), Appointment status counts, and Billing Paid/Unpaid totals (`Sum`) with optional date-range filtering.

## 8. Important Code Highlights to Remember
- **Automatic Bill Total (`management/models.py`):** `total_amount` has `editable=False`, and `Bill.save()` always sets `self.total_amount = consultation + other` before saving so totals never become inconsistent when fees are edited.
- **Safe Deletion (`management/views.py`):** Before deleting a Patient or Doctor, the view checks `.appointments.count()` and `.bills.count()` and blocks deletion on both `GET` and `POST` if related records exist.
- **N+1 Query Optimization:** Using `.select_related('patient', 'doctor')` fetches foreign-key data in a single SQL `JOIN` query instead of running extra queries per row.

---

## 9. 45 Possible Viva Questions with Simple Answers

### Section A: Project & Architecture (Q1–Q10)
1. **Q: What is your project about?**
   **A:** It is a web-based Hospital Management System built with Python Django and SQLite 3 to manage patients, doctors, appointments, billing, printable invoices, and hospital reports.
2. **Q: Why did you choose Django for this project?**
   **A:** Django comes with built-in authentication, ORM, form validation, CSRF protection, and admin tools, allowing us to build a secure, structured project cleanly.
3. **Q: What is Django's MVT architecture?**
   **A:** MVT stands for Model-View-Template: Model handles database tables (`models.py`), View handles request logic (`views.py`), and Template handles HTML presentation (`templates/`).
4. **Q: How is MVT different from MVC?**
   **A:** In MVC, the developer writes the Controller manually. In Django's MVT, Django's URL dispatcher acts as the controller and routes requests directly to our View functions.
5. **Q: Why did you use Function-Based Views (FBVs) instead of Class-Based Views?**
   **A:** FBVs are explicit, step-by-step Python functions (`def patient_list(request):`), which makes the request/response flow much easier for beginners to read and debug.
6. **Q: Why did you use SQLite 3 (`db.sqlite3`)?**
   **A:** SQLite 3 comes built into Python, stores the whole database in a single portable file (`db.sqlite3`), requires no external server setup, and works seamlessly with Django ORM.
7. **Q: What is Django ORM?**
   **A:** Object-Relational Mapping lets us write Python code like `Patient.objects.all()` instead of raw SQL `SELECT * FROM ...`, keeping code database-independent and preventing SQL injection.
8. **Q: What is the difference between `hms_project` and `management`?**
   **A:** `hms_project` is the main Django project configuration (`settings.py`, root `urls.py`), while `management` is the Django app containing our hospital models, forms, views, and tests.
9. **Q: What is a Python virtual environment (`.venv`) and why use it?**
   **A:** `.venv` isolates this project's Python packages (`Django 5.2.6`) from the global system Python so different projects never clash on package versions.
10. **Q: What does `manage.py` do?**
    **A:** It is Django's command-line utility used to run the server (`runserver`), create/apply migrations (`makemigrations`, `migrate`), create users (`createsuperuser`), and run tests (`test`).

### Section B: Database & Models (Q11–Q20)
11. **Q: Name the four models in your project.**
    **A:** `Patient`, `Doctor`, `Appointment`, and `Bill`.
12. **Q: What is a Primary Key?**
    **A:** A unique identifier for each row in a table (`patient_id`, `doctor_id`, `appointment_id`, `bill_id` using `AutoField(primary_key=True)`).
13. **Q: What is a Foreign Key? Where did you use it?**
    **A:** A Foreign Key links one table to another. `Appointment` has ForeignKeys to `Patient` and `Doctor`, and `Bill` has a ForeignKey to `Patient`.
14. **Q: Why does `Appointment` connect both `Patient` and `Doctor`?**
    **A:** Because each scheduled visit belongs to one patient seeing one doctor (a Many-to-One relationship from Appointment to both Patient and Doctor).
15. **Q: What does `on_delete=models.CASCADE` mean, and how did you prevent accidental deletion?**
    **A:** At the database level, `CASCADE` removes child records if a parent is deleted. To protect medical/billing history, our `patient_delete` and `doctor_delete` views explicitly check `.appointments.count()` and `.bills.count()` and block deletion if linked records exist.
16. **Q: What is `related_name` in a ForeignKey?**
    **A:** It gives a reverse lookup name on the parent object—for example, `patient.appointments.count()` or `patient.bills.all()`.
17. **Q: What is the difference between `makemigrations` and `migrate`?**
    **A:** `makemigrations` generates a Python migration blueprint (`0001_initial.py`) from `models.py`; `migrate` executes that blueprint on `db.sqlite3` to create or update tables.
18. **Q: Why did you use `DecimalField` instead of `FloatField` for billing amounts?**
    **A:** `DecimalField` stores exact decimal values (like `750.50`) without binary floating-point rounding errors, which is essential for financial calculations.
19. **Q: What is the purpose of `__str__()` in a model?**
    **A:** It returns a human-readable string (like `Dr. Arjun Kapoor (Cardiology)`) in Django Admin, dropdowns, and shell output instead of `Doctor object (1)`.
20. **Q: What does `auto_now_add=True` do on `registration_date` and `bill_date`?**
    **A:** It automatically saves the current date when a record is created for the first time and never overwrites it on later edits.

### Section C: Security & Authentication (Q21–Q27)
21. **Q: How are private pages protected in your HMS?**
    **A:** Every module view uses Django's `@login_required` decorator, which checks `request.user.is_authenticated` and redirects unauthenticated visitors to `/login/`.
22. **Q: How does Django store passwords safely?**
    **A:** Django never stores plain-text passwords; it hashes passwords with a salt (PBKDF2-SHA256) inside the `auth_user` table.
23. **Q: What is CSRF protection (`{% csrf_token %}`)?**
    **A:** Cross-Site Request Forgery protection adds a secret per-session token inside every `POST` form so malicious external websites cannot submit actions on a logged-in user's behalf.
24. **Q: Why did you implement Logout as a `POST` form instead of a simple `<a>` link?**
    **A:** Using `POST` with `{% csrf_token %}` prevents someone from forcing a user to log out via a fake link or `<img>` tag (CSRF logout protection).
25. **Q: What does `url_has_allowed_host_and_scheme` do in `login_view`?**
    **A:** It validates the `?next=` redirect URL to make sure login only redirects within our own host, preventing open-redirect vulnerabilities.
26. **Q: How do you prevent SQL injection?**
    **A:** By using Django ORM (`filter()`, `Q()`, `get_object_or_404()`), which automatically uses parameterized queries instead of string-concatenated SQL.
27. **Q: Why do you keep `SECRET_KEY` out of hardcoded backups?**
    **A:** Using `os.environ.get('DJANGO_SECRET_KEY', ...)` ensures production secrets are read from environment variables and never exposed in ZIP backups.

### Section D: Forms, Views & CRUD Logic (Q28–Q36)
28. **Q: Why use Django `ModelForm` instead of reading `request.POST` manually for every field?**
    **A:** `ModelForm` maps directly to model fields, applies built-in validators, binds `instance=` on edits, and saves cleanly via `form.save()`.
29. **Q: What does `get_object_or_404` do?**
    **A:** It tries to fetch a record by primary key and returns a clean `404 Not Found` page instead of crashing with a `500` server error if the ID does not exist.
30. **Q: What is the PRG (Post/Redirect/Get) pattern?**
    **A:** After a successful `POST` form submission (Add/Edit/Delete), the view returns `redirect(...)` to a `GET` URL so refreshing the browser never submits the form twice.
31. **Q: How does search work across multiple fields in Patient/Doctor/Appointment lists?**
    **A:** Using Django `Q` objects with `|` (OR) and `icontains` (case-insensitive partial match), plus `.isdigit()` for numeric ID searches.
32. **Q: Why did you put phone validation in a shared helper `validate_phone_number()`?**
    **A:** Both `PatientForm` and `DoctorForm` validate phone numbers (7–15 digits), so sharing one helper avoids duplicating validation code.
33. **Q: How do you prevent booking an appointment in the past or double-booking a doctor?**
    **A:** In `AppointmentForm.clean()`, we compare the chosen date/time against `timezone.localdate()` / `timezone.localtime().time()`, verify the doctor's availability is `'Available'`, and query for existing non-cancelled appointments for that doctor at the same date and time.
34. **Q: Why doesn't editing the status of an older appointment trigger a "past date" error?**
    **A:** `AppointmentForm.clean()` only enforces the past date/time check when creating a new appointment or changing the date/time field—not when only updating `status` or `reason`.
35. **Q: How does `Bill` ensure `total_amount` stays accurate if someone edits fees?**
    **A:** `total_amount` has `editable=False`, and `Bill.save()` always recalculates `consultation_fee + other_charges` before writing to SQLite.
36. **Q: Why use `select_related('patient', 'doctor')` in Dashboard and Appointment views?**
    **A:** It performs an SQL `JOIN` to load related Patient and Doctor records in one query instead of executing a separate query for every table row.

### Section E: Frontend, Reports & Testing (Q37–Q45)
37. **Q: How does `base.html` reduce code duplication?**
    **A:** All pages extend `base.html` (`{% extends 'base.html' %}`) and override `{% block title %}`, `{% block page_title %}`, and `{% block content %}`, reusing the sidebar, navbar, alerts, CSS, and JS.
38. **Q: How does the mobile responsive sidebar work?**
    **A:** Below `768px` width, CSS media queries hide the sidebar off-screen (`left: -260px`) and show a hamburger button; Vanilla JS toggles `.open` and `.active` classes to slide the drawer in and out.
39. **Q: How does the Print Bill feature work without hiding the rest of the UI manually?**
    **A:** The Print button calls `window.print()` via `main.js`, and CSS `@media print` sets `display: none !important` on `.sidebar`, `.topbar`, and `.no-print` elements.
40. **Q: How does the live bill total preview work on the Billing form?**
    **A:** `main.js` listens to `input` events on `#id_consultation_fee` and `#id_other_charges`, sums both numbers, and updates `#bill-total-preview` immediately—while the server still computes the final saved total in `Bill.save()`.
41. **Q: How are Dashboard and Reports statistics generated?**
    **A:** All numbers come live from Django ORM (`count()`, `Sum()`, `values().annotate(Count())`) on `db.sqlite3`—nothing is hardcoded.
42. **Q: How does the Reports date-range filter work?**
    **A:** `reports_view` parses `start_date` and `end_date` from `GET` parameters, validates `start_date <= end_date`, and applies `__gte` / `__lte` filters to `Appointment` and `Bill` querysets.
43. **Q: How are success and error notifications shown to the user?**
    **A:** Using Django's `messages` framework (`messages.success`, `messages.error`, `messages.info`), rendered as styled dismissible alert banners in `base.html` and `login.html`.
44. **Q: How did you test the application?**
    **A:** We wrote 37 automated Django tests in `management/tests.py` covering Authentication, Dashboard, Patients, Doctors, Appointments, Billing/Print Bill, and Reports, and verified every workflow live in the browser.
45. **Q: What command runs all automated tests?**
    **A:** `python manage.py test -v 2` inside the activated `.venv` in `HMS_Project\`.

---

## 10. Step-by-Step Faculty Demonstration Script (5–7 Minutes)

1. **Introduction (30 sec):** Open `HMS_Project` and explain the goal (digitizing patient, doctor, appointment, billing, and reporting workflows using Django MVT + SQLite 3).
2. **Start Server & Security Check (45 sec):**
   - Run `python manage.py runserver`.
   - Open `http://127.0.0.1:8000/` while logged out → show automatic redirect to `/login/?next=/` (`@login_required`).
   - Show invalid login error + `Show/Hide` password toggle, then log in.
3. **Dashboard Overview (30 sec):** Point out the 4 live SQLite statistic cards and Recent Appointments table.
4. **Patient Management (1 min):** Open **Patients** → Add a new patient (show validation if phone has letters, then save valid patient) → Search by name/ID → Edit patient → Show safe delete protection if linked records exist.
5. **Doctor Management (45 sec):** Open **Doctors** → Add a doctor (`Available`) → Show specialization search and availability badge.
6. **Appointment Management (1 min):** Open **Appointments** → Show validation (e.g., past date or `Not Available` doctor blocked) → Book a valid appointment → Filter by status → Edit status from `Pending` to `Confirmed`.
7. **Billing & Print Bill (1 min):** Open **Billing** → Enter Consultation Fee + Other Charges → Point out live JS total preview → Save → Edit fee/status to `Paid` → Open **Print** (`/bills/<id>/print/`) and show the clean invoice layout.
8. **Reports & Mobile View (45 sec):** Open **Reports** → Show live Patient, Doctor Specialization, Appointment, and Revenue summaries + date-range filter → Resize window to mobile width to demonstrate responsive drawer navigation.
9. **Wrap-Up (15 sec):** Click **Logout**, show automated tests passing (`python manage.py test`), and invite questions!
