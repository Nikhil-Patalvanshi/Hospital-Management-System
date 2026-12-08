from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Phase 5: Patient Management URLs
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/add/', views.patient_create, name='patient_create'),
    path('patients/<int:patient_id>/edit/', views.patient_update, name='patient_update'),
    path('patients/<int:patient_id>/delete/', views.patient_delete, name='patient_delete'),

    # Phase 6: Doctor Management URLs
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/add/', views.doctor_create, name='doctor_create'),
    path('doctors/<int:doctor_id>/edit/', views.doctor_update, name='doctor_update'),
    path('doctors/<int:doctor_id>/delete/', views.doctor_delete, name='doctor_delete'),

    # Phase 7: Appointment Management URLs
    path('appointments/', views.appointment_list, name='appointment_list'),
    path('appointments/add/', views.appointment_create, name='appointment_create'),
    path('appointments/<int:appointment_id>/edit/', views.appointment_update, name='appointment_update'),
    path('appointments/<int:appointment_id>/delete/', views.appointment_delete, name='appointment_delete'),

    # Phase 8: Billing Management URLs
    path('bills/', views.bill_list, name='bill_list'),
    path('bills/add/', views.bill_create, name='bill_create'),
    path('bills/<int:bill_id>/edit/', views.bill_update, name='bill_update'),
    path('bills/<int:bill_id>/delete/', views.bill_delete, name='bill_delete'),
    path('bills/<int:bill_id>/print/', views.bill_print, name='bill_print'),

    # Phase 9: Reports URL
    path('reports/', views.reports_view, name='reports'),
]
