from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Train, Route, Schedule, Station
from bookings.models import Booking
from django.db.models import Q
from datetime import datetime

def home(request):
    stations = Station.objects.all()
    featured_routes = Route.objects.select_related(
        'train', 'source', 'destination'
    ).filter(train__active=True)[:6]
    
    return render(request, 'trains/home.html', {
        'stations': stations,
        'featured_routes': featured_routes
    })

def search_trains(request):
    source = request.GET.get('source')
    destination = request.GET.get('destination')
    date = request.GET.get('date')
    
    schedules = Schedule.objects.select_related(
        'route__train',
        'route__source',
        'route__destination'
    ).filter(is_active=True)
    
    if source:
        schedules = schedules.filter(route__source_id=source)
    if destination:
        schedules = schedules.filter(route__destination_id=destination)
    if date:
        schedules = schedules.filter(date=date)
    
    stations = Station.objects.all()
    
    return render(request, 'trains/search.html', {
        'results': schedules,
        'stations': stations,
        'search_params': request.GET
    })

def train_detail(request, train_id):
    train = get_object_or_404(Train, id=train_id)
    routes = Route.objects.filter(train=train, is_active=True)
    
    return render(request, 'trains/train_detail.html', {
        'train': train,
        'routes': routes
    })

@login_required
def dashboard(request):
    upcoming_bookings = Booking.objects.filter(
        user=request.user,
        schedule__date__gte=datetime.now().date(),
        booking_status='CONFIRMED'
    ).select_related(
        'schedule__route__train',
        'schedule__route__source',
        'schedule__route__destination'
    ).order_by('schedule__date')
    
    past_bookings = Booking.objects.filter(
        user=request.user,
        schedule__date__lt=datetime.now().date()
    ).select_related(
        'schedule__route__train',
        'schedule__route__source',
        'schedule__route__destination'
    ).order_by('-schedule__date')
    
    # Calculate total distance traveled
    total_distance = sum(booking.schedule.route.distance for booking in past_bookings)
    
    # Simple reward points calculation (1 point per km)
    reward_points = total_distance
    
    return render(request, 'trains/dashboard.html', {
        'upcoming_bookings': upcoming_bookings,
        'past_bookings': past_bookings,
        'total_distance': total_distance,
        'reward_points': reward_points
    })

def about(request):
    return render(request, 'trains/about.html')

def contact(request):
    if request.method == 'POST':
        # Handle contact form submission here
        # For now, we'll just render the template
        pass
    return render(request, 'trains/contact.html')
