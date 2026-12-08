from decimal import Decimal
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Patient(models.Model):
    """Stores basic details of hospital patients."""

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    patient_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(130)]
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    registration_date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-patient_id']

    def __str__(self):
        return f"{self.full_name} (ID: {self.patient_id})"


class Doctor(models.Model):
    """Stores details and availability of hospital doctors."""

    AVAILABILITY_CHOICES = [
        ('Available', 'Available'),
        ('Not Available', 'Not Available'),
    ]

    doctor_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='Available',
    )

    class Meta:
        ordering = ['full_name']

    def __str__(self):
        return f"Dr. {self.full_name} ({self.specialization})"


class Appointment(models.Model):
    """Connects a Patient with a Doctor for a scheduled visit."""

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    appointment_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    reason = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending',
    )

    class Meta:
        ordering = ['-appointment_date', '-appointment_time']

    def __str__(self):
        return (
            f"Appointment #{self.appointment_id}: "
            f"{self.patient.full_name} with Dr. {self.doctor.full_name}"
        )


class Bill(models.Model):
    """Stores billing charges and payment status for a Patient."""

    PAYMENT_STATUS_CHOICES = [
        ('Paid', 'Paid'),
        ('Unpaid', 'Unpaid'),
    ]

    bill_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='bills',
    )
    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    other_charges = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    # editable=False prevents manual edits so total_amount always matches the fee sum
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        editable=False,
    )
    payment_status = models.CharField(
        max_length=10,
        choices=PAYMENT_STATUS_CHOICES,
        default='Unpaid',
    )
    bill_date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-bill_id']

    def save(self, *args, **kwargs):
        # Recalculate total_amount on every save so fee updates stay consistent
        consultation = self.consultation_fee or Decimal('0.00')
        other = self.other_charges or Decimal('0.00')
        self.total_amount = consultation + other
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Bill #{self.bill_id} - {self.patient.full_name} (Rs. {self.total_amount})"
