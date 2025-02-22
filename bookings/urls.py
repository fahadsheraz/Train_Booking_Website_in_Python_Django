from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('create/<int:schedule_id>/', views.create_booking, name='create'),
    path('list/', views.booking_list, name='list'),
    path('detail/<int:booking_id>/', views.booking_detail, name='detail'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel'),
    path('payment/<int:booking_id>/', views.payment, name='payment'),
    path('payment/success/<int:booking_id>/', views.payment_success, name='payment_success'),
    path('payment/cancel/<int:booking_id>/', views.payment_cancel, name='payment_cancel'),
    path('payment/process/<int:booking_id>/', views.payment, name='process_payment'),
    path('cancel_booking/<booking_id>/', views.cancel_booking, name='cancel_booking'),
]
