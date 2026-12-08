from datetime import date
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import AppointmentForm, BillForm, DoctorForm, PatientForm
from .models import Appointment, Bill, Doctor, Patient


def login_view(request):
    """Handle user sign-in using Django's built-in authentication."""
    # If already logged in, send user directly to the protected home page
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.GET.get('next') or request.POST.get('next', '')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
        else:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')

                # Redirect to the requested private page only if it belongs to this host
                if next_url and url_has_allowed_host_and_scheme(
                    next_url, allowed_hosts={request.get_host()}
                ):
                    return redirect(next_url)
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password. Please try again.')

    return render(request, 'login.html', {'next': next_url})


def logout_view(request):
    """Log out the current user safely on POST request."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out successfully.')
        return redirect('login')
    return redirect('home')


@login_required
def home(request):
    """
    Main Dashboard view (Phase 4).
    Queries live statistics and recent appointments from SQLite using Django ORM.
    """
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    available_doctors = Doctor.objects.filter(availability='Available').count()

    total_appointments = Appointment.objects.count()
    pending_appointments = Appointment.objects.filter(status='Pending').count()

    total_bills = Bill.objects.count()
    unpaid_bills = Bill.objects.filter(payment_status='Unpaid').count()
    paid_revenue = (
        Bill.objects.filter(payment_status='Paid')
        .aggregate(total=Sum('total_amount'))['total']
        or Decimal('0.00')
    )

    recent_appointments = (
        Appointment.objects.select_related('patient', 'doctor')
        .order_by('-appointment_date', '-appointment_time')[:5]
    )

    context = {
        'page_title': 'Dashboard',
        'active_page': 'home',
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'available_doctors': available_doctors,
        'total_appointments': total_appointments,
        'pending_appointments': pending_appointments,
        'total_bills': total_bills,
        'unpaid_bills': unpaid_bills,
        'paid_revenue': paid_revenue,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'home.html', context)


# ---------- Phase 5: Patient Management (CRUD + Search) ----------

@login_required
def patient_list(request):
    """Display all patients with search by Patient ID, Full Name, or Phone."""
    query = request.GET.get('q', '').strip()
    patients = Patient.objects.all().order_by('-patient_id')

    if query:
        search_filter = Q(full_name__icontains=query) | Q(phone__icontains=query)
        clean_id = query.lstrip('#')
        if clean_id.isdigit():
            search_filter |= Q(patient_id=int(clean_id))
        patients = patients.filter(search_filter)

    context = {
        'page_title': 'Patients',
        'active_page': 'patients',
        'patients': patients,
        'query': query,
    }
    return render(request, 'patients/patient_list.html', context)


@login_required
def patient_create(request):
    """Register a new patient using PatientForm."""
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save()
            messages.success(
                request,
                f'Patient "{patient.full_name}" (ID #{patient.patient_id}) registered successfully.',
            )
            return redirect('patient_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = PatientForm()

    context = {
        'page_title': 'Add Patient',
        'active_page': 'patients',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'patients/patient_form.html', context)


@login_required
def patient_update(request, patient_id):
    """Edit an existing patient's details."""
    patient = get_object_or_404(Patient, patient_id=patient_id)

    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            updated_patient = form.save()
            messages.success(
                request,
                f'Patient "{updated_patient.full_name}" (ID #{updated_patient.patient_id}) updated successfully.',
            )
            return redirect('patient_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = PatientForm(instance=patient)

    context = {
        'page_title': f'Edit Patient #{patient.patient_id}',
        'active_page': 'patients',
        'form': form,
        'patient': patient,
        'is_edit': True,
    }
    return render(request, 'patients/patient_form.html', context)


@login_required
def patient_delete(request, patient_id):
    """
    Confirm and delete a patient.
    Protects against silent deletion if related Appointments or Bills exist.
    """
    patient = get_object_or_404(Patient, patient_id=patient_id)
    appointment_count = patient.appointments.count()
    bill_count = patient.bills.count()
    has_related_records = appointment_count > 0 or bill_count > 0

    if request.method == 'POST':
        if has_related_records:
            messages.error(
                request,
                f'Cannot delete "{patient.full_name}" because {appointment_count} appointment(s) '
                f'and {bill_count} bill(s) are linked to this patient. '
                f'Related records are protected from silent deletion.',
            )
            return redirect('patient_list')

        patient_name = patient.full_name
        patient.delete()
        messages.success(request, f'Patient "{patient_name}" deleted successfully.')
        return redirect('patient_list')

    context = {
        'page_title': f'Delete Patient #{patient.patient_id}',
        'active_page': 'patients',
        'patient': patient,
        'appointment_count': appointment_count,
        'bill_count': bill_count,
        'has_related_records': has_related_records,
    }
    return render(request, 'patients/patient_confirm_delete.html', context)


# ---------- Phase 6: Doctor Management (CRUD + Search) ----------

@login_required
def doctor_list(request):
    """Display all doctors with search by Doctor ID, Name, Specialization, Phone, or Email."""
    query = request.GET.get('q', '').strip()
    doctors = Doctor.objects.all().order_by('-doctor_id')

    if query:
        search_filter = (
            Q(full_name__icontains=query)
            | Q(specialization__icontains=query)
            | Q(phone__icontains=query)
            | Q(email__icontains=query)
        )
        clean_id = query.lstrip('#')
        if clean_id.isdigit():
            search_filter |= Q(doctor_id=int(clean_id))
        doctors = doctors.filter(search_filter)

    context = {
        'page_title': 'Doctors',
        'active_page': 'doctors',
        'doctors': doctors,
        'query': query,
    }
    return render(request, 'doctors/doctor_list.html', context)


@login_required
def doctor_create(request):
    """Add a new doctor using DoctorForm."""
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            doctor = form.save()
            messages.success(
                request,
                f'Dr. "{doctor.full_name}" (ID #{doctor.doctor_id}) added successfully.',
            )
            return redirect('doctor_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = DoctorForm()

    context = {
        'page_title': 'Add Doctor',
        'active_page': 'doctors',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'doctors/doctor_form.html', context)


@login_required
def doctor_update(request, doctor_id):
    """Edit an existing doctor's profile and availability."""
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)

    if request.method == 'POST':
        form = DoctorForm(request.POST, instance=doctor)
        if form.is_valid():
            updated_doctor = form.save()
            messages.success(
                request,
                f'Dr. "{updated_doctor.full_name}" (ID #{updated_doctor.doctor_id}) updated successfully.',
            )
            return redirect('doctor_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = DoctorForm(instance=doctor)

    context = {
        'page_title': f'Edit Doctor #{doctor.doctor_id}',
        'active_page': 'doctors',
        'form': form,
        'doctor': doctor,
        'is_edit': True,
    }
    return render(request, 'doctors/doctor_form.html', context)


@login_required
def doctor_delete(request, doctor_id):
    """
    Confirm and delete a doctor.
    Protects against silent deletion if related Appointments exist.
    """
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    appointment_count = doctor.appointments.count()
    has_related_records = appointment_count > 0

    if request.method == 'POST':
        if has_related_records:
            messages.error(
                request,
                f'Cannot delete "Dr. {doctor.full_name}" because {appointment_count} appointment(s) '
                f'are linked to this doctor. Related records are protected from silent deletion.',
            )
            return redirect('doctor_list')

        doctor_name = doctor.full_name
        doctor.delete()
        messages.success(request, f'Dr. "{doctor_name}" deleted successfully.')
        return redirect('doctor_list')

    context = {
        'page_title': f'Delete Doctor #{doctor.doctor_id}',
        'active_page': 'doctors',
        'doctor': doctor,
        'appointment_count': appointment_count,
        'has_related_records': has_related_records,
    }
    return render(request, 'doctors/doctor_confirm_delete.html', context)


# ---------- Phase 7: Appointment Management (CRUD + Search/Filter) ----------

@login_required
def appointment_list(request):
    """Display all appointments with search and status filter."""
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    appointments = (
        Appointment.objects.select_related('patient', 'doctor')
        .order_by('-appointment_date', '-appointment_time')
    )

    if query:
        search_filter = (
            Q(patient__full_name__icontains=query)
            | Q(doctor__full_name__icontains=query)
            | Q(reason__icontains=query)
        )
        clean_id = query.lstrip('#')
        if clean_id.isdigit():
            search_filter |= Q(appointment_id=int(clean_id))
        appointments = appointments.filter(search_filter)

    valid_statuses = {choice[0] for choice in Appointment.STATUS_CHOICES}
    if status_filter in valid_statuses:
        appointments = appointments.filter(status=status_filter)
    else:
        status_filter = ''

    context = {
        'page_title': 'Appointments',
        'active_page': 'appointments',
        'appointments': appointments,
        'query': query,
        'status_filter': status_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    }
    return render(request, 'appointments/appointment_list.html', context)


@login_required
def appointment_create(request):
    """Book a new appointment for an existing Patient and Doctor."""
    has_patients = Patient.objects.exists()
    has_doctors = Doctor.objects.exists()

    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save()
            messages.success(
                request,
                f'Appointment #{appointment.appointment_id} booked for '
                f'{appointment.patient.full_name} with Dr. {appointment.doctor.full_name}.',
            )
            return redirect('appointment_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = AppointmentForm()

    context = {
        'page_title': 'Book Appointment',
        'active_page': 'appointments',
        'form': form,
        'is_edit': False,
        'has_patients': has_patients,
        'has_doctors': has_doctors,
    }
    return render(request, 'appointments/appointment_form.html', context)


@login_required
def appointment_update(request, appointment_id):
    """Edit an existing appointment or update its status."""
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)

    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            updated = form.save()
            messages.success(
                request,
                f'Appointment #{updated.appointment_id} updated successfully ({updated.status}).',
            )
            return redirect('appointment_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = AppointmentForm(instance=appointment)

    context = {
        'page_title': f'Edit Appointment #{appointment.appointment_id}',
        'active_page': 'appointments',
        'form': form,
        'appointment': appointment,
        'is_edit': True,
        'has_patients': True,
        'has_doctors': True,
    }
    return render(request, 'appointments/appointment_form.html', context)


@login_required
def appointment_delete(request, appointment_id):
    """Confirm and delete an appointment record."""
    appointment = get_object_or_404(
        Appointment.objects.select_related('patient', 'doctor'),
        appointment_id=appointment_id,
    )

    if request.method == 'POST':
        appt_id = appointment.appointment_id
        appointment.delete()
        messages.success(request, f'Appointment #{appt_id} deleted successfully.')
        return redirect('appointment_list')

    context = {
        'page_title': f'Delete Appointment #{appointment.appointment_id}',
        'active_page': 'appointments',
        'appointment': appointment,
    }
    return render(request, 'appointments/appointment_confirm_delete.html', context)


# ---------- Phase 8: Billing Management (CRUD + Search/Filter + Print Bill) ----------

@login_required
def bill_list(request):
    """Display all bills with search by Bill ID or Patient Name and Paid/Unpaid filter."""
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('payment_status', '').strip()

    bills = Bill.objects.select_related('patient').order_by('-bill_id')

    if query:
        search_filter = Q(patient__full_name__icontains=query)
        clean_id = query.lstrip('#')
        if clean_id.isdigit():
            search_filter |= Q(bill_id=int(clean_id))
        bills = bills.filter(search_filter)

    valid_statuses = {choice[0] for choice in Bill.PAYMENT_STATUS_CHOICES}
    if status_filter in valid_statuses:
        bills = bills.filter(payment_status=status_filter)
    else:
        status_filter = ''

    context = {
        'page_title': 'Billing',
        'active_page': 'bills',
        'bills': bills,
        'query': query,
        'status_filter': status_filter,
        'status_choices': Bill.PAYMENT_STATUS_CHOICES,
    }
    return render(request, 'bills/bill_list.html', context)


@login_required
def bill_create(request):
    """Generate a new bill for an existing Patient."""
    has_patients = Patient.objects.exists()

    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save()
            messages.success(
                request,
                f'Bill #{bill.bill_id} generated for {bill.patient.full_name} '
                f'(Total: Rs. {bill.total_amount}).',
            )
            return redirect('bill_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = BillForm()

    context = {
        'page_title': 'Generate Bill',
        'active_page': 'bills',
        'form': form,
        'is_edit': False,
        'has_patients': has_patients,
    }
    return render(request, 'bills/bill_form.html', context)


@login_required
def bill_update(request, bill_id):
    """Edit bill fees or payment status (total_amount recalculates automatically)."""
    bill = get_object_or_404(Bill.objects.select_related('patient'), bill_id=bill_id)

    if request.method == 'POST':
        form = BillForm(request.POST, instance=bill)
        if form.is_valid():
            updated_bill = form.save()
            messages.success(
                request,
                f'Bill #{updated_bill.bill_id} updated (Total: Rs. {updated_bill.total_amount}, '
                f'Status: {updated_bill.payment_status}).',
            )
            return redirect('bill_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = BillForm(instance=bill)

    context = {
        'page_title': f'Edit Bill #{bill.bill_id}',
        'active_page': 'bills',
        'form': form,
        'bill': bill,
        'is_edit': True,
        'has_patients': True,
    }
    return render(request, 'bills/bill_form.html', context)


@login_required
def bill_delete(request, bill_id):
    """Confirm and delete a bill record."""
    bill = get_object_or_404(Bill.objects.select_related('patient'), bill_id=bill_id)

    if request.method == 'POST':
        deleted_id = bill.bill_id
        bill.delete()
        messages.success(request, f'Bill #{deleted_id} deleted successfully.')
        return redirect('bill_list')

    context = {
        'page_title': f'Delete Bill #{bill.bill_id}',
        'active_page': 'bills',
        'bill': bill,
    }
    return render(request, 'bills/bill_confirm_delete.html', context)


@login_required
def bill_print(request, bill_id):
    """Render a clean printer-friendly invoice page for a single bill."""
    bill = get_object_or_404(Bill.objects.select_related('patient'), bill_id=bill_id)
    context = {
        'page_title': f'Print Bill #{bill.bill_id}',
        'active_page': 'bills',
        'bill': bill,
    }
    return render(request, 'bills/bill_print.html', context)


# ---------- Phase 9: Basic Reports ----------

@login_required
def reports_view(request):
    """Display live database-driven hospital reports with optional date-range filter."""
    start_date_str = request.GET.get('start_date', '').strip()
    end_date_str = request.GET.get('end_date', '').strip()
    start_date = None
    end_date = None

    if start_date_str:
        try:
            start_date = date.fromisoformat(start_date_str)
        except ValueError:
            messages.error(request, 'Invalid start date format. Please use YYYY-MM-DD.')
            start_date_str = ''

    if end_date_str:
        try:
            end_date = date.fromisoformat(end_date_str)
        except ValueError:
            messages.error(request, 'Invalid end date format. Please use YYYY-MM-DD.')
            end_date_str = ''

    if start_date and end_date and start_date > end_date:
        messages.error(request, 'Start date cannot be later than end date. Showing unfiltered records.')
        start_date = None
        end_date = None
        start_date_str = ''
        end_date_str = ''

    # Patient & Doctor summaries (overall hospital registry)
    total_patients = Patient.objects.count()
    male_patients = Patient.objects.filter(gender='Male').count()
    female_patients = Patient.objects.filter(gender='Female').count()
    other_patients = Patient.objects.filter(gender='Other').count()

    total_doctors = Doctor.objects.count()
    available_doctors = Doctor.objects.filter(availability='Available').count()
    unavailable_doctors = Doctor.objects.filter(availability='Not Available').count()
    specialization_summary = (
        Doctor.objects.values('specialization')
        .annotate(total=Count('doctor_id'))
        .order_by('-total', 'specialization')
    )

    # Appointments & Billing summaries (support optional date-range filtering)
    appointments_qs = Appointment.objects.all()
    bills_qs = Bill.objects.all()

    if start_date:
        appointments_qs = appointments_qs.filter(appointment_date__gte=start_date)
        bills_qs = bills_qs.filter(bill_date__gte=start_date)
    if end_date:
        appointments_qs = appointments_qs.filter(appointment_date__lte=end_date)
        bills_qs = bills_qs.filter(bill_date__lte=end_date)

    total_appointments = appointments_qs.count()
    pending_appointments = appointments_qs.filter(status='Pending').count()
    confirmed_appointments = appointments_qs.filter(status='Confirmed').count()
    completed_appointments = appointments_qs.filter(status='Completed').count()
    cancelled_appointments = appointments_qs.filter(status='Cancelled').count()

    total_bills = bills_qs.count()
    paid_bills_count = bills_qs.filter(payment_status='Paid').count()
    unpaid_bills_count = bills_qs.filter(payment_status='Unpaid').count()
    paid_revenue = (
        bills_qs.filter(payment_status='Paid')
        .aggregate(total=Sum('total_amount'))['total']
        or Decimal('0.00')
    )
    unpaid_amount = (
        bills_qs.filter(payment_status='Unpaid')
        .aggregate(total=Sum('total_amount'))['total']
        or Decimal('0.00')
    )
    total_billed_amount = paid_revenue + unpaid_amount

    context = {
        'page_title': 'Reports',
        'active_page': 'reports',
        'start_date': start_date_str,
        'end_date': end_date_str,
        'total_patients': total_patients,
        'male_patients': male_patients,
        'female_patients': female_patients,
        'other_patients': other_patients,
        'total_doctors': total_doctors,
        'available_doctors': available_doctors,
        'unavailable_doctors': unavailable_doctors,
        'specialization_summary': specialization_summary,
        'total_appointments': total_appointments,
        'pending_appointments': pending_appointments,
        'confirmed_appointments': confirmed_appointments,
        'completed_appointments': completed_appointments,
        'cancelled_appointments': cancelled_appointments,
        'total_bills': total_bills,
        'paid_bills_count': paid_bills_count,
        'unpaid_bills_count': unpaid_bills_count,
        'paid_revenue': paid_revenue,
        'unpaid_amount': unpaid_amount,
        'total_billed_amount': total_billed_amount,
    }
    return render(request, 'reports.html', context)
