from django import forms
from django.utils import timezone
from .models import Appointment, Bill, Doctor, Patient


def validate_phone_number(phone):
    """Shared validator ensuring phone numbers contain 7-15 digits."""
    cleaned = phone.strip()
    digits_only = cleaned.replace('+', '').replace('-', '').replace(' ', '')
    if not digits_only.isdigit():
        raise forms.ValidationError('Phone number must contain digits only.')
    if len(digits_only) < 7 or len(digits_only) > 15:
        raise forms.ValidationError('Phone number must be between 7 and 15 digits.')
    return cleaned


class PatientForm(forms.ModelForm):
    """Beginner-friendly ModelForm for registering and editing a Patient."""

    class Meta:
        model = Patient
        fields = ['full_name', 'age', 'gender', 'phone', 'address']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter full name',
            }),
            'age': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 130,
                'placeholder': 'Enter age (0 - 130)',
            }),
            'gender': forms.Select(attrs={
                'class': 'form-control',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter 10-digit phone number',
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter residential address',
            }),
        }

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if len(full_name) < 2:
            raise forms.ValidationError('Full name must be at least 2 characters long.')
        return full_name

    def clean_phone(self):
        return validate_phone_number(self.cleaned_data.get('phone', ''))

    def clean_address(self):
        address = self.cleaned_data.get('address', '').strip()
        if not address:
            raise forms.ValidationError('Address cannot be empty.')
        return address


class DoctorForm(forms.ModelForm):
    """Beginner-friendly ModelForm for adding and editing a Doctor."""

    class Meta:
        model = Doctor
        fields = ['full_name', 'specialization', 'phone', 'email', 'availability']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter doctor full name',
            }),
            'specialization': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Cardiology, Pediatrics, Orthopedics',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter 10-digit phone number',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'doctor@hospital.com',
            }),
            'availability': forms.Select(attrs={
                'class': 'form-control',
            }),
        }

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if len(full_name) < 2:
            raise forms.ValidationError('Doctor name must be at least 2 characters long.')
        return full_name

    def clean_specialization(self):
        specialization = self.cleaned_data.get('specialization', '').strip()
        if len(specialization) < 2:
            raise forms.ValidationError('Specialization must be at least 2 characters long.')
        return specialization

    def clean_phone(self):
        return validate_phone_number(self.cleaned_data.get('phone', ''))

    def clean_email(self):
        return self.cleaned_data.get('email', '').strip().lower()


class AppointmentForm(forms.ModelForm):
    """Beginner-friendly ModelForm for booking and editing an Appointment."""

    class Meta:
        model = Appointment
        fields = [
            'patient',
            'doctor',
            'appointment_date',
            'appointment_time',
            'reason',
            'status',
        ]
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'doctor': forms.Select(attrs={'class': 'form-control'}),
            'appointment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'appointment_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
            }),
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describe symptoms or visit purpose',
            }),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('full_name')
        self.fields['doctor'].queryset = Doctor.objects.order_by('full_name')
        self.fields['patient'].empty_label = '-- Select Patient --'
        self.fields['doctor'].empty_label = '-- Select Doctor --'

    def clean_reason(self):
        reason = self.cleaned_data.get('reason', '').strip()
        if len(reason) < 3:
            raise forms.ValidationError('Please enter a brief reason (at least 3 characters).')
        return reason

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        appt_date = cleaned_data.get('appointment_date')
        appt_time = cleaned_data.get('appointment_time')
        status = cleaned_data.get('status')

        is_new = self.instance.pk is None
        date_or_time_changed = (
            is_new
            or appt_date != self.instance.appointment_date
            or appt_time != self.instance.appointment_time
        )

        if appt_date and appt_time and date_or_time_changed:
            today = timezone.localdate()
            now_time = timezone.localtime().time()
            if appt_date < today:
                self.add_error('appointment_date', 'Appointment date cannot be in the past.')
            elif appt_date == today and appt_time < now_time:
                self.add_error('appointment_time', 'Appointment time cannot be in the past.')

        if doctor and status != 'Cancelled':
            doctor_changed = is_new or doctor.pk != self.instance.doctor_id
            if doctor_changed and doctor.availability != 'Available':
                self.add_error('doctor', f'Dr. {doctor.full_name} is currently Not Available.')

        if doctor and appt_date and appt_time and status != 'Cancelled':
            conflict_qs = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appt_date,
                appointment_time=appt_time,
            ).exclude(status='Cancelled')
            if self.instance.pk:
                conflict_qs = conflict_qs.exclude(pk=self.instance.pk)
            if conflict_qs.exists():
                raise forms.ValidationError(
                    f'Dr. {doctor.full_name} already has an appointment at this date and time.'
                )

        return cleaned_data


class BillForm(forms.ModelForm):
    """Beginner-friendly ModelForm for creating and editing a Patient Bill."""

    class Meta:
        model = Bill
        fields = ['patient', 'consultation_fee', 'other_charges', 'payment_status']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'consultation_fee': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': 'e.g., 500.00',
            }),
            'other_charges': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': 'e.g., 250.00',
            }),
            'payment_status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('full_name')
        self.fields['patient'].empty_label = '-- Select Patient --'

    def clean_consultation_fee(self):
        fee = self.cleaned_data.get('consultation_fee')
        if fee is not None and fee < 0:
            raise forms.ValidationError('Consultation fee cannot be negative.')
        return fee

    def clean_other_charges(self):
        charges = self.cleaned_data.get('other_charges')
        if charges is not None and charges < 0:
            raise forms.ValidationError('Other charges cannot be negative.')
        return charges
