from django.contrib import admin
from .models import Appointment, Bill, Doctor, Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'full_name', 'age', 'gender', 'phone', 'registration_date')
    search_fields = ('full_name', 'phone')
    list_filter = ('gender', 'registration_date')
    readonly_fields = ('registration_date',)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('doctor_id', 'full_name', 'specialization', 'phone', 'email', 'availability')
    search_fields = ('full_name', 'specialization', 'email')
    list_filter = ('availability', 'specialization')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'appointment_id',
        'patient',
        'doctor',
        'appointment_date',
        'appointment_time',
        'status',
    )
    search_fields = ('patient__full_name', 'doctor__full_name', 'reason')
    list_filter = ('status', 'appointment_date')


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = (
        'bill_id',
        'patient',
        'consultation_fee',
        'other_charges',
        'total_amount',
        'payment_status',
        'bill_date',
    )
    search_fields = ('patient__full_name',)
    list_filter = ('payment_status', 'bill_date')
    readonly_fields = ('total_amount', 'bill_date')
