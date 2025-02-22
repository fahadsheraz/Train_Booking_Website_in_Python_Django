from django.core.management.base import BaseCommand
from trains.models import Train, Route, Schedule
from bookings.models import Booking
from django.contrib.auth import get_user_model
from tabulate import tabulate
from datetime import datetime

User = get_user_model()

class Command(BaseCommand):
    help = 'Run the train booking system command line interface'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Welcome to Train Ticket Booking System'))
        
        while True:
            self.stdout.write("\nMain Menu:")
            self.stdout.write("1. View Available Trains")
            self.stdout.write("2. Book a Ticket")
            self.stdout.write("3. Cancel Booking")
            self.stdout.write("4. View Bookings")
            self.stdout.write("5. Exit")
            
            choice = input("\nEnter your choice (1-5): ")
            
            if choice == '1':
                self.view_trains()
            elif choice == '2':
                self.book_ticket()
            elif choice == '3':
                self.cancel_booking()
            elif choice == '4':
                self.view_bookings()
            elif choice == '5':
                self.stdout.write(self.style.SUCCESS('\nThank you for using Train Ticket Booking System!'))
                break
            else:
                self.stdout.write(self.style.ERROR('\nInvalid choice! Please try again.'))
            
            input("\nPress Enter to continue...")
    
    def view_trains(self):
        schedules = Schedule.objects.select_related('route__train', 'route__source', 'route__destination').all()
        
        if not schedules:
            self.stdout.write(self.style.WARNING('\nNo trains available.'))
            return
            
        headers = ['ID', 'Train', 'From', 'To', 'Departure', 'Arrival', 'Available Seats', 'Fare']
        rows = []
        
        for schedule in schedules:
            rows.append([
                schedule.id,
                schedule.route.train.name,
                schedule.route.source.name,
                schedule.route.destination.name,
                schedule.route.departure_time.strftime('%H:%M'),
                schedule.route.arrival_time.strftime('%H:%M'),
                schedule.available_seats,
                f'₹{schedule.route.base_fare}'
            ])
        
        self.stdout.write('\n' + tabulate(rows, headers=headers, tablefmt='grid'))
    
    def book_ticket(self):
        try:
            schedule_id = int(input("\nEnter Schedule ID: "))
            num_tickets = int(input("Enter number of tickets: "))
            
            schedule = Schedule.objects.select_related('route__train').get(id=schedule_id)
            
            if schedule.available_seats < num_tickets:
                self.stdout.write(self.style.ERROR('\nNot enough seats available!'))
                return
                
            # For demo purposes, we'll use the first user in the system
            user = User.objects.first()
            if not user:
                self.stdout.write(self.style.ERROR('\nNo users in the system. Please create a user first.'))
                return
            
            total_fare = schedule.route.base_fare * num_tickets
            
            booking = Booking.objects.create(
                user=user,
                schedule=schedule,
                num_tickets=num_tickets,
                total_fare=total_fare,
                booking_status='CONFIRMED'
            )
            
            schedule.available_seats -= num_tickets
            schedule.save()
            
            self.stdout.write(self.style.SUCCESS(f'\nBooking successful! Booking ID: {booking.id}'))
            self.stdout.write(f'Total fare: ₹{total_fare}')
            
        except Schedule.DoesNotExist:
            self.stdout.write(self.style.ERROR('\nInvalid Schedule ID!'))
        except ValueError:
            self.stdout.write(self.style.ERROR('\nPlease enter valid numbers!'))
    
    def cancel_booking(self):
        try:
            booking_id = int(input("\nEnter Booking ID: "))
            
            booking = Booking.objects.select_related('schedule').get(id=booking_id)
            
            if booking.booking_status == 'CANCELLED':
                self.stdout.write(self.style.ERROR('\nBooking is already cancelled!'))
                return
            
            booking.booking_status = 'CANCELLED'
            booking.save()
            
            booking.schedule.available_seats += booking.num_tickets
            booking.schedule.save()
            
            self.stdout.write(self.style.SUCCESS('\nBooking cancelled successfully!'))
            
        except Booking.DoesNotExist:
            self.stdout.write(self.style.ERROR('\nInvalid Booking ID!'))
        except ValueError:
            self.stdout.write(self.style.ERROR('\nPlease enter a valid Booking ID!'))
    
    def view_bookings(self):
        # For demo purposes, we'll show all bookings
        bookings = Booking.objects.select_related(
            'user', 
            'schedule__route__train',
            'schedule__route__source',
            'schedule__route__destination'
        ).all()
        
        if not bookings:
            self.stdout.write(self.style.WARNING('\nNo bookings found.'))
            return
            
        headers = ['Booking ID', 'User', 'Train', 'From', 'To', 'Date', 'Tickets', 'Status', 'Total Fare']
        rows = []
        
        for booking in bookings:
            rows.append([
                booking.id,
                booking.user.username,
                booking.schedule.route.train.name,
                booking.schedule.route.source.name,
                booking.schedule.route.destination.name,
                booking.created_at.strftime('%Y-%m-%d'),
                booking.num_tickets,
                booking.booking_status,
                f'₹{booking.total_fare}'
            ])
        
        self.stdout.write('\n' + tabulate(rows, headers=headers, tablefmt='grid'))
