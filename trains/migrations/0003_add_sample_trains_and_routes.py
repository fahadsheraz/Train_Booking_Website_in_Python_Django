from django.db import migrations
from django.utils import timezone
from datetime import time, timedelta
from django.utils.text import slugify

def add_sample_data(apps, schema_editor):
    Train = apps.get_model('trains', 'Train')
    Route = apps.get_model('trains', 'Route')
    Schedule = apps.get_model('trains', 'Schedule')
    Station = apps.get_model('trains', 'Station')
    
    # Create trains
    trains_data = [
        {
            'name': 'Karachi Express',
            'number': 'KE-001',
            'total_seats': 500,
            'description': 'Premium express service between Karachi and Lahore',
            'amenities': 'WiFi,AC,Food Service,Charging Points',
            'active': True,
            'slug': slugify('Karachi Express'),
            'train_type': 'EXPRESS'
        },
        {
            'name': 'Tezgam Express',
            'number': 'TE-002',
            'total_seats': 450,
            'description': 'Fast service connecting major cities',
            'amenities': 'AC,Food Service,Charging Points',
            'active': True,
            'slug': slugify('Tezgam Express'),
            'train_type': 'EXPRESS'
        },
        {
            'name': 'Pakistan Express',
            'number': 'PE-003',
            'total_seats': 400,
            'description': 'Connecting Peshawar to Karachi',
            'amenities': 'WiFi,AC,Food Service,Entertainment System',
            'active': True,
            'slug': slugify('Pakistan Express'),
            'train_type': 'EXPRESS'
        },
        {
            'name': 'Khyber Mail',
            'number': 'KM-004',
            'total_seats': 350,
            'description': 'Historic route through scenic locations',
            'amenities': 'AC,Food Service,Scenic Views',
            'active': True,
            'slug': slugify('Khyber Mail'),
            'train_type': 'SUPERFAST'
        },
        {
            'name': 'Shalimar Express',
            'number': 'SE-005',
            'total_seats': 400,
            'description': 'Luxury service with premium amenities',
            'amenities': 'WiFi,AC,Premium Food,Entertainment,Lounge',
            'active': True,
            'slug': slugify('Shalimar Express'),
            'train_type': 'EXPRESS'
        }
    ]
    
    created_trains = {}
    for train_data in trains_data:
        train = Train.objects.create(**train_data)
        created_trains[train.name] = train
    
    # Get some stations
    karachi = Station.objects.get(code='KCT')
    lahore = Station.objects.get(code='LHR')
    rawalpindi = Station.objects.get(code='RWP')
    peshawar = Station.objects.get(code='PSC')
    quetta = Station.objects.get(code='QTA')
    multan = Station.objects.get(code='MUX')
    faisalabad = Station.objects.get(code='FSD')
    hyderabad = Station.objects.get(code='HDD')
    
    # Create routes
    routes_data = [
        # Karachi Express Routes
        {
            'train': created_trains['Karachi Express'],
            'source': karachi,
            'destination': lahore,
            'distance': 1200,
            'departure_time': time(8, 0),
            'arrival_time': time(23, 30),
            'base_fare': 3500
        },
        {
            'train': created_trains['Karachi Express'],
            'source': lahore,
            'destination': karachi,
            'distance': 1200,
            'departure_time': time(9, 0),
            'arrival_time': time(23, 45),
            'base_fare': 3500
        },
        
        # Tezgam Express Routes
        {
            'train': created_trains['Tezgam Express'],
            'source': lahore,
            'destination': rawalpindi,
            'distance': 375,
            'departure_time': time(6, 30),
            'arrival_time': time(12, 30),
            'base_fare': 1500
        },
        {
            'train': created_trains['Tezgam Express'],
            'source': rawalpindi,
            'destination': peshawar,
            'distance': 180,
            'departure_time': time(14, 0),
            'arrival_time': time(17, 0),
            'base_fare': 800
        },
        
        # Pakistan Express Routes
        {
            'train': created_trains['Pakistan Express'],
            'source': peshawar,
            'destination': lahore,
            'distance': 520,
            'departure_time': time(7, 0),
            'arrival_time': time(15, 30),
            'base_fare': 2000
        },
        {
            'train': created_trains['Pakistan Express'],
            'source': lahore,
            'destination': karachi,
            'distance': 1200,
            'departure_time': time(16, 30),
            'arrival_time': time(8, 0),
            'base_fare': 3500
        },
        
        # Khyber Mail Routes
        {
            'train': created_trains['Khyber Mail'],
            'source': karachi,
            'destination': quetta,
            'distance': 690,
            'departure_time': time(10, 0),
            'arrival_time': time(23, 0),
            'base_fare': 2500
        },
        {
            'train': created_trains['Khyber Mail'],
            'source': quetta,
            'destination': peshawar,
            'distance': 1500,
            'departure_time': time(8, 0),
            'arrival_time': time(23, 30),
            'base_fare': 4000
        },
        
        # Shalimar Express Routes
        {
            'train': created_trains['Shalimar Express'],
            'source': lahore,
            'destination': faisalabad,
            'distance': 180,
            'departure_time': time(9, 0),
            'arrival_time': time(12, 0),
            'base_fare': 800
        },
        {
            'train': created_trains['Shalimar Express'],
            'source': faisalabad,
            'destination': multan,
            'distance': 250,
            'departure_time': time(13, 0),
            'arrival_time': time(17, 0),
            'base_fare': 1000
        }
    ]
    
    # Create routes and schedules
    for route_data in routes_data:
        route = Route.objects.create(**route_data)
        
        # Create schedules for the next 30 days
        for i in range(30):
            schedule_date = timezone.now().date() + timedelta(days=i)
            Schedule.objects.create(
                route=route,
                date=schedule_date,
                available_seats=route.train.total_seats,
                is_active=True
            )

def remove_sample_data(apps, schema_editor):
    Train = apps.get_model('trains', 'Train')
    Route = apps.get_model('trains', 'Route')
    Schedule = apps.get_model('trains', 'Schedule')
    
    Schedule.objects.all().delete()
    Route.objects.all().delete()
    Train.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ('trains', '0002_add_pakistan_stations'),
    ]

    operations = [
        migrations.RunPython(add_sample_data, remove_sample_data),
    ]
