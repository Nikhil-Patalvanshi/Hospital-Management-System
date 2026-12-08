from datetime import date, time, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Appointment, Bill, Doctor, Patient


class AuthenticationTests(TestCase):
    """Tests login, logout, and @login_required page protection."""

    def setUp(self):
        self.username = 'staffuser'
        self.password = 'StaffTestPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )

    def test_home_redirects_anonymous_user_to_login(self):
        response = self.client.get(reverse('home'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('home')}")

    def test_valid_login_opens_home(self):
        response = self.client.post(
            reverse('login'),
            {'username': self.username, 'password': self.password},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.username)
        self.assertContains(response, 'HMS Portal')

    def test_invalid_login_shows_error(self):
        response = self.client.post(
            reverse('login'),
            {'username': self.username, 'password': 'WrongPassword'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_logout_blocks_home_again(self):
        self.client.login(username=self.username, password=self.password)
        logout_response = self.client.post(reverse('logout'))
        self.assertRedirects(logout_response, reverse('login'))

        home_response = self.client.get(reverse('home'))
        self.assertRedirects(home_response, f"{reverse('login')}?next={reverse('home')}")


class DashboardTests(TestCase):
    """Tests that dashboard statistics and recent appointments match database rows."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='adminstaff',
            password='StaffTestPass123!',
        )
        self.client.login(username='adminstaff', password='StaffTestPass123!')

    def test_dashboard_empty_database(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_patients'], 0)
        self.assertEqual(response.context['total_doctors'], 0)
        self.assertEqual(response.context['total_appointments'], 0)
        self.assertEqual(response.context['paid_revenue'], Decimal('0.00'))
        self.assertContains(response, 'No appointments recorded yet.')

    def test_dashboard_live_statistics_and_recent_appointments(self):
        p1 = Patient.objects.create(
            full_name='Aarav Patel',
            age=30,
            gender='Male',
            phone='9876543210',
            address='Pune',
        )
        p2 = Patient.objects.create(
            full_name='Neha Verma',
            age=25,
            gender='Female',
            phone='9876543211',
            address='Mumbai',
        )
        d1 = Doctor.objects.create(
            full_name='Rohan Mehta',
            specialization='Cardiology',
            phone='9988776655',
            email='rohan@hms.local',
            availability='Available',
        )
        Doctor.objects.create(
            full_name='Priya Nair',
            specialization='Neurology',
            phone='9988776656',
            email='priya@hms.local',
            availability='Not Available',
        )

        # Create 6 appointments to confirm dashboard shows only latest 5
        for idx in range(1, 7):
            Appointment.objects.create(
                patient=p1 if idx % 2 else p2,
                doctor=d1,
                appointment_date=date(2026, 12, 10 + idx),
                appointment_time=time(10, 0),
                reason=f'Visit {idx}',
                status='Pending' if idx <= 2 else 'Confirmed',
            )

        Bill.objects.create(
            patient=p1,
            consultation_fee=Decimal('500.00'),
            other_charges=Decimal('250.00'),
            payment_status='Paid',
        )
        Bill.objects.create(
            patient=p2,
            consultation_fee=Decimal('300.00'),
            other_charges=Decimal('100.00'),
            payment_status='Unpaid',
        )

        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_patients'], 2)
        self.assertEqual(response.context['total_doctors'], 2)
        self.assertEqual(response.context['available_doctors'], 1)
        self.assertEqual(response.context['total_appointments'], 6)
        self.assertEqual(response.context['pending_appointments'], 2)
        self.assertEqual(response.context['total_bills'], 2)
        self.assertEqual(response.context['unpaid_bills'], 1)
        self.assertEqual(response.context['paid_revenue'], Decimal('750.00'))
        self.assertEqual(len(response.context['recent_appointments']), 5)
        self.assertContains(response, 'Rs. 750.00')
        self.assertContains(response, 'Dr. Rohan Mehta')

    def test_recent_appointments_ordering_and_select_related(self):
        p = Patient.objects.create(
            full_name='Kavya Joshi',
            age=27,
            gender='Female',
            phone='9876501234',
            address='Jaipur',
        )
        d = Doctor.objects.create(
            full_name='Suresh Iyer',
            specialization='Orthopedics',
            phone='9988001122',
            email='suresh@hms.local',
            availability='Available',
        )

        # Create appointments out of chronological order (including same-date times)
        a_oldest = Appointment.objects.create(
            patient=p, doctor=d,
            appointment_date=date(2026, 12, 1), appointment_time=time(9, 0),
            reason='Oldest', status='Completed',
        )
        a_same_date_late = Appointment.objects.create(
            patient=p, doctor=d,
            appointment_date=date(2026, 12, 15), appointment_time=time(16, 30),
            reason='Same date late', status='Confirmed',
        )
        a_same_date_early = Appointment.objects.create(
            patient=p, doctor=d,
            appointment_date=date(2026, 12, 15), appointment_time=time(9, 15),
            reason='Same date early', status='Pending',
        )
        a_newest = Appointment.objects.create(
            patient=p, doctor=d,
            appointment_date=date(2026, 12, 20), appointment_time=time(11, 0),
            reason='Newest', status='Pending',
        )
        a_mid1 = Appointment.objects.create(
            patient=p, doctor=d,
            appointment_date=date(2026, 12, 10), appointment_time=time(10, 0),
            reason='Mid 1', status='Confirmed',
        )
        a_mid2 = Appointment.objects.create(
            patient=p, doctor=d,
            appointment_date=date(2026, 12, 12), appointment_time=time(14, 0),
            reason='Mid 2', status='Confirmed',
        )

        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

        recent = list(response.context['recent_appointments'])
        expected_order = [
            a_newest.appointment_id,
            a_same_date_late.appointment_id,
            a_same_date_early.appointment_id,
            a_mid2.appointment_id,
            a_mid1.appointment_id,
        ]
        self.assertEqual([a.appointment_id for a in recent], expected_order)
        self.assertNotIn(a_oldest.appointment_id, [a.appointment_id for a in recent])

        # Verify select_related('patient', 'doctor') fetches related objects in 1 query
        with self.assertNumQueries(1):
            qs = (
                Appointment.objects.select_related('patient', 'doctor')
                .order_by('-appointment_date', '-appointment_time')[:5]
            )
            names = [(item.patient.full_name, item.doctor.full_name) for item in qs]
        self.assertEqual(len(names), 5)
        self.assertEqual(names[0], ('Kavya Joshi', 'Suresh Iyer'))


class PatientManagementTests(TestCase):
    """Tests Patient CRUD, search, validation, auth protection, and safe deletion."""

    def setUp(self):
        self.username = 'reception'
        self.password = 'StaffTestPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )

    def _login(self):
        self.client.login(username=self.username, password=self.password)

    def test_unauthenticated_access_redirects_to_login(self):
        p = Patient.objects.create(
            full_name='Demo Patient',
            age=40,
            gender='Male',
            phone='9876543210',
            address='Pune',
        )
        urls = [
            reverse('patient_list'),
            reverse('patient_create'),
            reverse('patient_update', args=[p.patient_id]),
            reverse('patient_delete', args=[p.patient_id]),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_patient_list_empty_and_populated(self):
        self._login()
        empty_resp = self.client.get(reverse('patient_list'))
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, 'No patients registered yet.')

        p = Patient.objects.create(
            full_name='Riya Sharma',
            age=26,
            gender='Female',
            phone='9812345678',
            address='Delhi',
        )
        list_resp = self.client.get(reverse('patient_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, f'#{p.patient_id}')
        self.assertContains(list_resp, 'Riya Sharma')
        self.assertContains(list_resp, '9812345678')

    def test_add_patient_valid_and_invalid(self):
        self._login()
        invalid_resp = self.client.post(
            reverse('patient_create'),
            {
                'full_name': 'A',
                'age': 150,
                'gender': 'Male',
                'phone': 'invalid-abc',
                'address': '   ',
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertEqual(Patient.objects.count(), 0)
        self.assertContains(invalid_resp, 'Full name must be at least 2 characters long.')
        self.assertContains(invalid_resp, 'Phone number must contain digits only.')

        valid_resp = self.client.post(
            reverse('patient_create'),
            {
                'full_name': 'Vikram Singh',
                'age': 34,
                'gender': 'Male',
                'phone': '9876509876',
                'address': 'Sector 14, Gurgaon',
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        self.assertEqual(Patient.objects.count(), 1)
        patient = Patient.objects.first()
        self.assertIsNotNone(patient.patient_id)
        self.assertIsNotNone(patient.registration_date)
        self.assertContains(valid_resp, 'Vikram Singh')

    def test_edit_patient_valid_and_invalid(self):
        self._login()
        patient = Patient.objects.create(
            full_name='Ananya Roy',
            age=29,
            gender='Female',
            phone='9123456789',
            address='Kolkata',
        )

        invalid_resp = self.client.post(
            reverse('patient_update', args=[patient.patient_id]),
            {
                'full_name': 'Ananya Roy',
                'age': -5,
                'gender': 'Female',
                'phone': '123',
                'address': 'Kolkata',
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        patient.refresh_from_db()
        self.assertEqual(patient.age, 29)

        valid_resp = self.client.post(
            reverse('patient_update', args=[patient.patient_id]),
            {
                'full_name': 'Ananya Roy Sen',
                'age': 30,
                'gender': 'Female',
                'phone': '9123456780',
                'address': 'Salt Lake, Kolkata',
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        patient.refresh_from_db()
        self.assertEqual(patient.full_name, 'Ananya Roy Sen')
        self.assertEqual(patient.age, 30)
        self.assertEqual(patient.phone, '9123456780')

    def test_search_patients_by_id_name_phone_and_empty(self):
        self._login()
        p1 = Patient.objects.create(
            full_name='Karan Malhotra',
            age=38,
            gender='Male',
            phone='9911223344',
            address='Chandigarh',
        )
        p2 = Patient.objects.create(
            full_name='Sneha Kapoor',
            age=24,
            gender='Female',
            phone='8877665544',
            address='Shimla',
        )

        # Search by Name
        r_name = self.client.get(reverse('patient_list'), {'q': 'Karan'})
        self.assertContains(r_name, 'Karan Malhotra')
        self.assertNotContains(r_name, 'Sneha Kapoor')

        # Search by Phone
        r_phone = self.client.get(reverse('patient_list'), {'q': '887766'})
        self.assertContains(r_phone, 'Sneha Kapoor')
        self.assertNotContains(r_phone, 'Karan Malhotra')

        # Search by Patient ID
        r_id = self.client.get(reverse('patient_list'), {'q': str(p1.patient_id)})
        self.assertContains(r_id, 'Karan Malhotra')
        self.assertNotContains(r_id, 'Sneha Kapoor')

        # Empty search result
        r_none = self.client.get(reverse('patient_list'), {'q': 'NoSuchName999'})
        self.assertContains(r_none, 'No patients matched')

    def test_delete_patient_without_related_records(self):
        self._login()
        patient = Patient.objects.create(
            full_name='Delete Safe',
            age=45,
            gender='Other',
            phone='9000011111',
            address='Surat',
        )

        get_resp = self.client.get(reverse('patient_delete', args=[patient.patient_id]))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Confirm Delete')

        post_resp = self.client.post(
            reverse('patient_delete', args=[patient.patient_id]),
            follow=True,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertFalse(Patient.objects.filter(patient_id=patient.patient_id).exists())

    def test_delete_patient_blocked_when_appointments_or_bills_exist(self):
        self._login()
        patient = Patient.objects.create(
            full_name='Protected Patient',
            age=50,
            gender='Male',
            phone='9988771122',
            address='Nagpur',
        )
        doctor = Doctor.objects.create(
            full_name='Arjun Rao',
            specialization='General Medicine',
            phone='9811122233',
            email='arjun@hms.local',
            availability='Available',
        )
        Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=date(2026, 12, 20),
            appointment_time=time(10, 30),
            reason='Fever',
            status='Confirmed',
        )
        Bill.objects.create(
            patient=patient,
            consultation_fee=Decimal('400.00'),
            other_charges=Decimal('100.00'),
            payment_status='Unpaid',
        )

        get_resp = self.client.get(reverse('patient_delete', args=[patient.patient_id]))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Deletion Blocked')
        self.assertNotContains(get_resp, 'Confirm Delete')

        # Even a direct POST must NOT delete the patient or related records
        post_resp = self.client.post(
            reverse('patient_delete', args=[patient.patient_id]),
            follow=True,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertTrue(Patient.objects.filter(patient_id=patient.patient_id).exists())
        self.assertEqual(Appointment.objects.filter(patient=patient).count(), 1)
        self.assertEqual(Bill.objects.filter(patient=patient).count(), 1)
        self.assertContains(post_resp, 'Related records are protected from silent deletion.')


class DoctorManagementTests(TestCase):
    """Tests Doctor CRUD, search, validation, auth protection, and safe deletion."""

    def setUp(self):
        self.username = 'admin_doc'
        self.password = 'StaffTestPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )

    def _login(self):
        self.client.login(username=self.username, password=self.password)

    def test_unauthenticated_doctor_urls_redirect_to_login(self):
        d = Doctor.objects.create(
            full_name='Meera Nair',
            specialization='Cardiology',
            phone='9876543210',
            email='meera@hms.local',
            availability='Available',
        )
        urls = [
            reverse('doctor_list'),
            reverse('doctor_create'),
            reverse('doctor_update', args=[d.doctor_id]),
            reverse('doctor_delete', args=[d.doctor_id]),
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertRedirects(resp, f"{reverse('login')}?next={url}")

    def test_doctor_list_empty_and_populated(self):
        self._login()
        empty_resp = self.client.get(reverse('doctor_list'))
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, 'No doctors registered yet.')

        d = Doctor.objects.create(
            full_name='Suresh Iyer',
            specialization='Orthopedics',
            phone='9911223344',
            email='suresh@hms.local',
            availability='Available',
        )
        list_resp = self.client.get(reverse('doctor_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, f'#{d.doctor_id}')
        self.assertContains(list_resp, 'Dr. Suresh Iyer')
        self.assertContains(list_resp, 'Orthopedics')

    def test_add_doctor_valid_invalid_and_duplicate_email(self):
        self._login()
        invalid_resp = self.client.post(
            reverse('doctor_create'),
            {
                'full_name': 'X',
                'specialization': 'A',
                'phone': 'bad-phone',
                'email': 'not-an-email',
                'availability': 'Available',
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertEqual(Doctor.objects.count(), 0)
        self.assertContains(invalid_resp, 'Doctor name must be at least 2 characters long.')
        self.assertContains(invalid_resp, 'Phone number must contain digits only.')

        valid_resp = self.client.post(
            reverse('doctor_create'),
            {
                'full_name': 'Rohan Verma',
                'specialization': 'Neurology',
                'phone': '9876501234',
                'email': 'Rohan@HMS.Local',
                'availability': 'Available',
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        self.assertEqual(Doctor.objects.count(), 1)
        doc = Doctor.objects.first()
        self.assertEqual(doc.email, 'rohan@hms.local')
        self.assertContains(valid_resp, 'Dr. Rohan Verma')

        # Duplicate email must fail validation
        dup_resp = self.client.post(
            reverse('doctor_create'),
            {
                'full_name': 'Another Doctor',
                'specialization': 'ENT',
                'phone': '9876509999',
                'email': 'rohan@hms.local',
                'availability': 'Available',
            },
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertEqual(Doctor.objects.count(), 1)

    def test_edit_doctor_valid_and_invalid(self):
        self._login()
        doc = Doctor.objects.create(
            full_name='Anjali Deshmukh',
            specialization='Pediatrics',
            phone='9123456789',
            email='anjali@hms.local',
            availability='Available',
        )

        invalid_resp = self.client.post(
            reverse('doctor_update', args=[doc.doctor_id]),
            {
                'full_name': 'Anjali Deshmukh',
                'specialization': 'Pediatrics',
                'phone': '12',
                'email': 'anjali@hms.local',
                'availability': 'Available',
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        doc.refresh_from_db()
        self.assertEqual(doc.phone, '9123456789')

        valid_resp = self.client.post(
            reverse('doctor_update', args=[doc.doctor_id]),
            {
                'full_name': 'Anjali Kulkarni',
                'specialization': 'Neonatology',
                'phone': '9123456700',
                'email': 'anjali@hms.local',
                'availability': 'Not Available',
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        doc.refresh_from_db()
        self.assertEqual(doc.full_name, 'Anjali Kulkarni')
        self.assertEqual(doc.specialization, 'Neonatology')
        self.assertEqual(doc.availability, 'Not Available')

    def test_search_doctors_by_id_name_specialization_phone_and_empty(self):
        self._login()
        d1 = Doctor.objects.create(
            full_name='Vikram Batra',
            specialization='Cardiology',
            phone='9911002200',
            email='vikram@hms.local',
            availability='Available',
        )
        Doctor.objects.create(
            full_name='Nisha Menon',
            specialization='Dermatology',
            phone='8877001122',
            email='nisha@hms.local',
            availability='Not Available',
        )

        r_name = self.client.get(reverse('doctor_list'), {'q': 'Vikram'})
        self.assertContains(r_name, 'Dr. Vikram Batra')
        self.assertNotContains(r_name, 'Dr. Nisha Menon')

        r_spec = self.client.get(reverse('doctor_list'), {'q': 'Dermatology'})
        self.assertContains(r_spec, 'Dr. Nisha Menon')
        self.assertNotContains(r_spec, 'Dr. Vikram Batra')

        r_phone = self.client.get(reverse('doctor_list'), {'q': '991100'})
        self.assertContains(r_phone, 'Dr. Vikram Batra')
        self.assertNotContains(r_phone, 'Dr. Nisha Menon')

        r_id = self.client.get(reverse('doctor_list'), {'q': f'#{d1.doctor_id}'})
        self.assertContains(r_id, 'Dr. Vikram Batra')
        self.assertNotContains(r_id, 'Dr. Nisha Menon')

        r_empty = self.client.get(reverse('doctor_list'), {'q': 'UnknownSpecXYZ'})
        self.assertContains(r_empty, 'No doctors matched')

    def test_delete_doctor_without_appointments(self):
        self._login()
        doc = Doctor.objects.create(
            full_name='Temp Doctor',
            specialization='General',
            phone='9000022222',
            email='tempdoc@hms.local',
            availability='Available',
        )
        get_resp = self.client.get(reverse('doctor_delete', args=[doc.doctor_id]))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Confirm Delete')

        post_resp = self.client.post(
            reverse('doctor_delete', args=[doc.doctor_id]),
            follow=True,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertFalse(Doctor.objects.filter(doctor_id=doc.doctor_id).exists())

    def test_delete_doctor_blocked_when_appointments_exist(self):
        self._login()
        p = Patient.objects.create(
            full_name='Amit Shah',
            age=35,
            gender='Male',
            phone='9876543210',
            address='Ahmedabad',
        )
        doc = Doctor.objects.create(
            full_name='Protected Doctor',
            specialization='Surgery',
            phone='9988776655',
            email='protected_doc@hms.local',
            availability='Available',
        )
        Appointment.objects.create(
            patient=p,
            doctor=doc,
            appointment_date=date(2026, 12, 22),
            appointment_time=time(11, 30),
            reason='Consultation',
            status='Confirmed',
        )

        get_resp = self.client.get(reverse('doctor_delete', args=[doc.doctor_id]))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Deletion Blocked')
        self.assertNotContains(get_resp, 'Confirm Delete')

        post_resp = self.client.post(
            reverse('doctor_delete', args=[doc.doctor_id]),
            follow=True,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertTrue(Doctor.objects.filter(doctor_id=doc.doctor_id).exists())
        self.assertEqual(Appointment.objects.filter(doctor=doc).count(), 1)
        self.assertContains(post_resp, 'Related records are protected from silent deletion.')


class AppointmentManagementTests(TestCase):
    """Tests Appointment CRUD, date/time validation, status management, and search/filter."""

    def setUp(self):
        self.username = 'appt_staff'
        self.password = 'StaffTestPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )
        self.patient = Patient.objects.create(
            full_name='Riya Mehta',
            age=28,
            gender='Female',
            phone='9876543210',
            address='Pune',
        )
        self.doctor = Doctor.objects.create(
            full_name='Arjun Kapoor',
            specialization='Cardiology',
            phone='9988776655',
            email='arjun@hms.local',
            availability='Available',
        )
        self.unavailable_doctor = Doctor.objects.create(
            full_name='Kiran Rao',
            specialization='Dermatology',
            phone='9988776600',
            email='kiran@hms.local',
            availability='Not Available',
        )
        self.future_date = date.today() + timedelta(days=3)
        self.past_date = date.today() - timedelta(days=2)

    def _login(self):
        self.client.login(username=self.username, password=self.password)

    def test_unauthenticated_appointment_urls_redirect(self):
        appt = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=self.future_date,
            appointment_time=time(10, 0),
            reason='Routine checkup',
            status='Pending',
        )
        urls = [
            reverse('appointment_list'),
            reverse('appointment_create'),
            reverse('appointment_update', args=[appt.appointment_id]),
            reverse('appointment_delete', args=[appt.appointment_id]),
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertRedirects(resp, f"{reverse('login')}?next={url}")

    def test_appointment_list_empty_and_populated(self):
        self._login()
        empty_resp = self.client.get(reverse('appointment_list'))
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, 'No appointments booked yet.')

        appt = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=self.future_date,
            appointment_time=time(11, 30),
            reason='Chest pain checkup',
            status='Confirmed',
        )
        list_resp = self.client.get(reverse('appointment_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, f'#{appt.appointment_id}')
        self.assertContains(list_resp, 'Riya Mehta')
        self.assertContains(list_resp, 'Dr. Arjun Kapoor')
        self.assertContains(list_resp, 'Confirmed')

    def test_book_appointment_validations(self):
        self._login()

        # Past date rejected
        past_resp = self.client.post(
            reverse('appointment_create'),
            {
                'patient': self.patient.patient_id,
                'doctor': self.doctor.doctor_id,
                'appointment_date': self.past_date.isoformat(),
                'appointment_time': '10:30',
                'reason': 'Annual checkup',
                'status': 'Pending',
            },
        )
        self.assertEqual(past_resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)
        self.assertContains(past_resp, 'Appointment date cannot be in the past.')

        # Unavailable doctor rejected
        unavail_resp = self.client.post(
            reverse('appointment_create'),
            {
                'patient': self.patient.patient_id,
                'doctor': self.unavailable_doctor.doctor_id,
                'appointment_date': self.future_date.isoformat(),
                'appointment_time': '10:30',
                'reason': 'Skin rash',
                'status': 'Pending',
            },
        )
        self.assertEqual(unavail_resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)
        self.assertContains(unavail_resp, 'is currently Not Available.')

        # Short reason rejected
        short_reason_resp = self.client.post(
            reverse('appointment_create'),
            {
                'patient': self.patient.patient_id,
                'doctor': self.doctor.doctor_id,
                'appointment_date': self.future_date.isoformat(),
                'appointment_time': '10:30',
                'reason': 'Hi',
                'status': 'Pending',
            },
        )
        self.assertEqual(short_reason_resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)

        # Valid booking succeeds
        valid_resp = self.client.post(
            reverse('appointment_create'),
            {
                'patient': self.patient.patient_id,
                'doctor': self.doctor.doctor_id,
                'appointment_date': self.future_date.isoformat(),
                'appointment_time': '10:30',
                'reason': 'Follow-up heart checkup',
                'status': 'Pending',
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)

        # Double booking same doctor at same date/time rejected
        conflict_resp = self.client.post(
            reverse('appointment_create'),
            {
                'patient': self.patient.patient_id,
                'doctor': self.doctor.doctor_id,
                'appointment_date': self.future_date.isoformat(),
                'appointment_time': '10:30',
                'reason': 'Second booking conflict',
                'status': 'Confirmed',
            },
        )
        self.assertEqual(conflict_resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertContains(conflict_resp, 'already has an appointment at this date and time.')

    def test_edit_appointment_and_status_update(self):
        self._login()
        # Even if an existing appointment is on a past date, updating its status works
        appt = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=self.past_date,
            appointment_time=time(9, 30),
            reason='Initial consult',
            status='Confirmed',
        )

        resp = self.client.post(
            reverse('appointment_update', args=[appt.appointment_id]),
            {
                'patient': self.patient.patient_id,
                'doctor': self.doctor.doctor_id,
                'appointment_date': self.past_date.isoformat(),
                'appointment_time': '09:30',
                'reason': 'Initial consult completed',
                'status': 'Completed',
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        appt.refresh_from_db()
        self.assertEqual(appt.status, 'Completed')
        self.assertEqual(appt.reason, 'Initial consult completed')

    def test_search_and_filter_appointments(self):
        self._login()
        p2 = Patient.objects.create(
            full_name='Dev Sharma',
            age=42,
            gender='Male',
            phone='9111222333',
            address='Delhi',
        )
        a1 = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=self.future_date,
            appointment_time=time(10, 0),
            reason='Migraine review',
            status='Pending',
        )
        a2 = Appointment.objects.create(
            patient=p2,
            doctor=self.doctor,
            appointment_date=self.future_date,
            appointment_time=time(12, 0),
            reason='Blood pressure check',
            status='Confirmed',
        )

        r_query = self.client.get(reverse('appointment_list'), {'q': 'Dev'})
        self.assertContains(r_query, 'Dev Sharma')
        self.assertNotContains(r_query, 'Riya Mehta')

        r_status = self.client.get(reverse('appointment_list'), {'status': 'Pending'})
        self.assertContains(r_status, f'#{a1.appointment_id}')
        self.assertNotContains(r_status, f'#{a2.appointment_id}')

        r_empty = self.client.get(reverse('appointment_list'), {'q': 'NoMatchXYZ'})
        self.assertContains(r_empty, 'No appointments matched your current search or status filter.')

    def test_delete_appointment(self):
        self._login()
        appt = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=self.future_date,
            appointment_time=time(14, 0),
            reason='Dental consult',
            status='Cancelled',
        )
        get_resp = self.client.get(reverse('appointment_delete', args=[appt.appointment_id]))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Confirm Delete')

        post_resp = self.client.post(
            reverse('appointment_delete', args=[appt.appointment_id]),
            follow=True,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertFalse(Appointment.objects.filter(appointment_id=appt.appointment_id).exists())


class BillingManagementTests(TestCase):
    """Tests Bill CRUD, automatic total calculation, search/filter, print bill, and auth."""

    def setUp(self):
        self.username = 'billing_staff'
        self.password = 'StaffTestPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )
        self.patient = Patient.objects.create(
            full_name='Sonal Kulkarni',
            age=31,
            gender='Female',
            phone='9822334455',
            address='Pune',
        )

    def _login(self):
        self.client.login(username=self.username, password=self.password)

    def test_unauthenticated_bill_urls_redirect(self):
        bill = Bill.objects.create(
            patient=self.patient,
            consultation_fee=Decimal('500.00'),
            other_charges=Decimal('100.00'),
            payment_status='Unpaid',
        )
        urls = [
            reverse('bill_list'),
            reverse('bill_create'),
            reverse('bill_update', args=[bill.bill_id]),
            reverse('bill_delete', args=[bill.bill_id]),
            reverse('bill_print', args=[bill.bill_id]),
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertRedirects(resp, f"{reverse('login')}?next={url}")

    def test_bill_list_empty_and_populated(self):
        self._login()
        empty_resp = self.client.get(reverse('bill_list'))
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, 'No bills generated yet.')

        bill = Bill.objects.create(
            patient=self.patient,
            consultation_fee=Decimal('600.00'),
            other_charges=Decimal('150.00'),
            payment_status='Paid',
        )
        list_resp = self.client.get(reverse('bill_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, f'#{bill.bill_id}')
        self.assertContains(list_resp, 'Sonal Kulkarni')
        self.assertContains(list_resp, 'Rs. 750.00')
        self.assertContains(list_resp, 'Paid')

    def test_generate_bill_calculation_and_validation(self):
        self._login()

        # Negative fee rejected
        invalid_resp = self.client.post(
            reverse('bill_create'),
            {
                'patient': self.patient.patient_id,
                'consultation_fee': '-100.00',
                'other_charges': '50.00',
                'payment_status': 'Unpaid',
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertEqual(Bill.objects.count(), 0)
        self.assertContains(invalid_resp, 'Consultation fee cannot be negative.')

        # Valid bill calculates total_amount automatically
        valid_resp = self.client.post(
            reverse('bill_create'),
            {
                'patient': self.patient.patient_id,
                'consultation_fee': '500.00',
                'other_charges': '250.50',
                'payment_status': 'Unpaid',
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        self.assertEqual(Bill.objects.count(), 1)
        bill = Bill.objects.first()
        self.assertEqual(bill.total_amount, Decimal('750.50'))
        self.assertContains(valid_resp, 'Rs. 750.50')

    def test_edit_bill_recalculates_total_and_updates_status(self):
        self._login()
        bill = Bill.objects.create(
            patient=self.patient,
            consultation_fee=Decimal('400.00'),
            other_charges=Decimal('100.00'),
            payment_status='Unpaid',
        )
        self.assertEqual(bill.total_amount, Decimal('500.00'))

        resp = self.client.post(
            reverse('bill_update', args=[bill.bill_id]),
            {
                'patient': self.patient.patient_id,
                'consultation_fee': '450.00',
                'other_charges': '200.00',
                'payment_status': 'Paid',
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        bill.refresh_from_db()
        self.assertEqual(bill.total_amount, Decimal('650.00'))
        self.assertEqual(bill.payment_status, 'Paid')
        self.assertContains(resp, 'Rs. 650.00')

        # Dashboard Collected Revenue should also reflect this Paid bill
        dash_resp = self.client.get(reverse('home'))
        self.assertEqual(dash_resp.context['paid_revenue'], Decimal('650.00'))

    def test_search_and_filter_bills(self):
        self._login()
        p2 = Patient.objects.create(
            full_name='Manish Tiwari',
            age=45,
            gender='Male',
            phone='9811002200',
            address='Lucknow',
        )
        b1 = Bill.objects.create(
            patient=self.patient,
            consultation_fee=Decimal('500.00'),
            other_charges=Decimal('0.00'),
            payment_status='Paid',
        )
        b2 = Bill.objects.create(
            patient=p2,
            consultation_fee=Decimal('300.00'),
            other_charges=Decimal('100.00'),
            payment_status='Unpaid',
        )

        r_name = self.client.get(reverse('bill_list'), {'q': 'Manish'})
        self.assertContains(r_name, f'#{b2.bill_id}')
        self.assertNotContains(r_name, f'#{b1.bill_id}')

        r_id = self.client.get(reverse('bill_list'), {'q': f'#{b1.bill_id}'})
        self.assertContains(r_id, 'Sonal Kulkarni')
        self.assertNotContains(r_id, 'Manish Tiwari')

        r_status = self.client.get(reverse('bill_list'), {'payment_status': 'Unpaid'})
        self.assertContains(r_status, f'#{b2.bill_id}')
        self.assertNotContains(r_status, f'#{b1.bill_id}')

        r_empty = self.client.get(reverse('bill_list'), {'q': 'NoSuchBill999'})
        self.assertContains(r_empty, 'No bills matched your current search or payment status filter.')

    def test_print_bill_view_renders_invoice(self):
        self._login()
        bill = Bill.objects.create(
            patient=self.patient,
            consultation_fee=Decimal('700.00'),
            other_charges=Decimal('150.00'),
            payment_status='Paid',
        )
        resp = self.client.get(reverse('bill_print', args=[bill.bill_id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, f'Invoice #{bill.bill_id}')
        self.assertContains(resp, 'Sonal Kulkarni')
        self.assertContains(resp, 'Rs. 700.00')
        self.assertContains(resp, 'Rs. 150.00')
        self.assertContains(resp, 'Rs. 850.00')
        self.assertContains(resp, 'Print Invoice')

    def test_delete_bill(self):
        self._login()
        bill = Bill.objects.create(
            patient=self.patient,
            consultation_fee=Decimal('300.00'),
            other_charges=Decimal('50.00'),
            payment_status='Unpaid',
        )
        get_resp = self.client.get(reverse('bill_delete', args=[bill.bill_id]))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Confirm Delete')

        post_resp = self.client.post(
            reverse('bill_delete', args=[bill.bill_id]),
            follow=True,
        )
        self.assertEqual(post_resp.status_code, 200)
        self.assertFalse(Bill.objects.filter(bill_id=bill.bill_id).exists())


class ReportsTests(TestCase):
    """Tests Phase 9 Reports view, ORM aggregations, date filters, and auth protection."""

    def setUp(self):
        self.username = 'reports_user'
        self.password = 'StaffTestPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )

    def _login(self):
        self.client.login(username=self.username, password=self.password)

    def test_unauthenticated_reports_redirects_to_login(self):
        url = reverse('reports')
        resp = self.client.get(url)
        self.assertRedirects(resp, f"{reverse('login')}?next={url}")

    def test_reports_empty_database(self):
        self._login()
        resp = self.client.get(reverse('reports'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['total_patients'], 0)
        self.assertEqual(resp.context['total_doctors'], 0)
        self.assertEqual(resp.context['total_appointments'], 0)
        self.assertEqual(resp.context['total_bills'], 0)
        self.assertEqual(resp.context['paid_revenue'], Decimal('0.00'))
        self.assertEqual(resp.context['unpaid_amount'], Decimal('0.00'))
        self.assertContains(resp, 'No doctor specialization records found yet.')

    def test_reports_aggregations_and_date_range_filter(self):
        self._login()
        p1 = Patient.objects.create(
            full_name='Aarav Joshi', age=29, gender='Male', phone='9876543210', address='Pune'
        )
        p2 = Patient.objects.create(
            full_name='Neha Roy', age=24, gender='Female', phone='9876543211', address='Delhi'
        )
        d1 = Doctor.objects.create(
            full_name='Meera Nair',
            specialization='Cardiology',
            phone='9988776655',
            email='meera_r@hms.local',
            availability='Available',
        )
        d2 = Doctor.objects.create(
            full_name='Vikram Rao',
            specialization='Cardiology',
            phone='9988776656',
            email='vikram_r@hms.local',
            availability='Not Available',
        )

        Appointment.objects.create(
            patient=p1,
            doctor=d1,
            appointment_date=date(2026, 12, 10),
            appointment_time=time(10, 0),
            reason='Checkup 1',
            status='Completed',
        )
        Appointment.objects.create(
            patient=p2,
            doctor=d1,
            appointment_date=date(2026, 12, 20),
            appointment_time=time(11, 0),
            reason='Checkup 2',
            status='Pending',
        )

        Bill.objects.create(
            patient=p1,
            consultation_fee=Decimal('500.00'),
            other_charges=Decimal('200.00'),
            payment_status='Paid',
        )
        Bill.objects.create(
            patient=p2,
            consultation_fee=Decimal('400.00'),
            other_charges=Decimal('100.00'),
            payment_status='Unpaid',
        )

        resp = self.client.get(reverse('reports'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['total_patients'], 2)
        self.assertEqual(resp.context['male_patients'], 1)
        self.assertEqual(resp.context['female_patients'], 1)
        self.assertEqual(resp.context['total_doctors'], 2)
        self.assertEqual(resp.context['available_doctors'], 1)
        self.assertEqual(resp.context['unavailable_doctors'], 1)
        self.assertEqual(resp.context['total_appointments'], 2)
        self.assertEqual(resp.context['completed_appointments'], 1)
        self.assertEqual(resp.context['pending_appointments'], 1)
        self.assertEqual(resp.context['paid_revenue'], Decimal('700.00'))
        self.assertEqual(resp.context['unpaid_amount'], Decimal('500.00'))
        self.assertEqual(resp.context['total_billed_amount'], Decimal('1200.00'))
        self.assertContains(resp, 'Cardiology')
        self.assertContains(resp, 'Rs. 1200.00')

        # Date-range filter narrows appointments to only Dec 15 - Dec 25
        filtered = self.client.get(
            reverse('reports'),
            {'start_date': '2026-12-15', 'end_date': '2026-12-25'},
        )
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(filtered.context['total_appointments'], 1)
        self.assertEqual(filtered.context['pending_appointments'], 1)
        self.assertEqual(filtered.context['completed_appointments'], 0)

        # Invalid range (start > end) shows warning and falls back to unfiltered
        bad_range = self.client.get(
            reverse('reports'),
            {'start_date': '2026-12-25', 'end_date': '2026-12-10'},
        )
        self.assertEqual(bad_range.status_code, 200)
        self.assertContains(bad_range, 'Start date cannot be later than end date.')
        self.assertEqual(bad_range.context['total_appointments'], 2)
