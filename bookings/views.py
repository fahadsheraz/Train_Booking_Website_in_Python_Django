from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from trains.models import Schedule
from .models import Booking, Payment, PaymentReceipt
from django.conf import settings
from decimal import Decimal
import uuid
from django.core.mail import send_mail


# Create your views here.

@login_required
def create_booking(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)
    
    if request.method == 'POST':
        num_tickets = int(request.POST.get('passengers', 1))
        journey_date = request.POST.get('journey_date')
        
        if schedule.available_seats < num_tickets:
            messages.error(request, 'Not enough seats available!')
            return redirect('trains:train_detail', train_id=schedule.route.train.id)
        
        total_fare = schedule.route.base_fare * num_tickets
        
        # Generate unique booking number
        # booking_number = str(uuid.uuid4().hex[:10]).upper()
         #Generate sequential booking number
        last_booking = Booking.objects.order_by('-id').first()
        next_id = last_booking.id + 1 if last_booking else 1
        booking_number = f'BKG-{next_id:06d}'  # Example: BKG-000001
        
        
        # Create booking
        booking = Booking.objects.create(
            user=request.user,
            schedule=schedule,
            total_passengers=num_tickets,
            total_fare=total_fare,
            journey_date=journey_date,
            booking_status='PENDING',
            booking_number=booking_number  # Assign unique booking number
        )
        
        # Update available seats
        schedule.available_seats -= num_tickets
        schedule.save()
        
        return redirect('bookings:payment', booking_id=booking.id)
        
    return render(request, 'bookings/create_booking.html', {
        'schedule': schedule
    })

@login_required
def booking_list(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')
    return render(request, 'bookings/booking_list.html', {
        'bookings': bookings
    })

@login_required
def booking_detail(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'bookings/booking_detail.html', {
        'booking': booking
    })

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.booking_status == 'CANCELLED':
        messages.error(request, 'This booking is already cancelled!')
        return redirect('bookings:detail', booking_id=booking_id)
    
    if request.method == 'POST':
        booking.booking_status = 'CANCELLED'
        booking.save()
        
        # Return seats to available pool
        booking.schedule.available_seats += booking.total_passengers
        booking.schedule.save()
        
        messages.success(request, 'Booking cancelled successfully!')
        return redirect('bookings:list')
    
    return render(request, 'bookings/cancel_booking.html', {
        'booking': booking
    })

@login_required
def payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.booking_status != 'PENDING':
        messages.error(request, 'Invalid booking status for payment!')
        return redirect('bookings:detail', booking_id=booking_id)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        if not payment_method:
            messages.error(request, 'Please select a payment method.')
            return redirect('bookings:payment', booking_id=booking_id)

        # In a real application, integrate with a payment gateway here
        # For demo purposes, we'll just create a payment record
        Payment.objects.create(
            booking=booking,
            amount=booking.total_fare,
            status='SUCCESS',
            payment_method=payment_method #request.POST.get('payment_method', 'CARD')
        )
        
        booking.booking_status = 'CONFIRMED'
        booking.save()
        
        messages.success(request, f'Payment successful via {payment_method}! Your booking is confirmed.')
        return redirect('bookings:payment_success', booking_id=booking_id)
    
    return render(request, 'bookings/payment.html', {
        'booking': booking,
        'key': settings.STRIPE_PUBLISHABLE_KEY,  # If using Stripe
    })

@login_required
def payment_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if request.method == "POST":
        payment_method = request.POST.get("payment_method")
        receipt = request.FILES.get("payment_receipt")  # Getting the uploaded file

        if payment_method == "bank_transfer" and receipt:
            # Save receipt in database
            receipt_obj = PaymentReceipt(booking=booking, receipt=receipt)
            receipt_obj.save()

            # Send email notification to admin
            send_mail(
                "New Payment Receipt Uploaded",
                f"A new payment receipt has been uploaded for Booking ID: {booking.id}",
                settings.DEFAULT_FROM_EMAIL,
                ["admin@example.com"],
            )

            return redirect("bookings:payment_success")  # Redirect to success page

    return render(request, "payment.html", {"booking": booking})

@login_required
def payment_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'bookings/payment_success.html', {
        'booking': booking
    })

@login_required
def payment_cancel(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    messages.error(request, 'Payment was cancelled.')
    return redirect('bookings:payment', booking_id=booking_id)
