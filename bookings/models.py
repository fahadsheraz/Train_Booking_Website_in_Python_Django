from django.db import models
from django.conf import settings
from trains.models import Schedule
from django.utils import timezone
import uuid
# Create your models here.

class Booking(models.Model):
    BOOKING_STATUS = (
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    )
    
    PAYMENT_STATUS = (
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('REFUNDED', 'Refunded'),
        ('FAILED', 'Failed'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='bookings')
    booking_number = models.CharField(max_length=20, unique=True)
    journey_date = models.DateField(default=timezone.now)
    total_passengers = models.PositiveIntegerField()
    total_fare = models.DecimalField(max_digits=10, decimal_places=2)
    booking_status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='PENDING')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='PENDING')
    booking_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)
    # num_tickets = models.PositiveIntegerField()
    
    def __str__(self):
        return f"Booking {self.booking_number} - {self.user.username}"
    
    class Meta:
        ordering = ['-booking_date']

class Passenger(models.Model):
    GENDER_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    )
    
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='passengers')
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    seat_number = models.CharField(max_length=10)
    id_type = models.CharField(max_length=50)
    id_number = models.CharField(max_length=50)
    
    def __str__(self):
        return f"{self.name} - Booking {self.booking.booking_number}"

class Payment(models.Model):
    PAYMENT_METHOD = (
        ('CREDIT_CARD', 'Credit Card'),
        ('DEBIT_CARD', 'Debit Card'),
        ('UPI', 'UPI'),
        ('NET_BANKING', 'Net Banking'),
        ('WALLET', 'Wallet'),
    )
    
    
    
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD)
    transaction_id = models.CharField(max_length=100, unique=True, default=uuid.uuid4)
    payment_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Booking.PAYMENT_STATUS)
    
    def __str__(self):
        return f"Payment {self.transaction_id} - Booking {self.booking.booking_number}"
    
    
    
class PaymentReceipt(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    receipt = models.FileField(upload_to="receipts/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Receipt for Booking {self.booking.id}" 
