from django.db import models
from django.utils.text import slugify

# Create your models here.

class Station(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    address = models.TextField()
    
    def __str__(self):
        return f"{self.name} ({self.code})"

class Train(models.Model):
    TRAIN_TYPES = (
        ('EXPRESS', 'Express'),
        ('PASSENGER', 'Passenger'),
        ('SUPERFAST', 'Superfast'),
        ('LOCAL', 'Local'),
    )
    
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20, unique=True)
    train_type = models.CharField(max_length=20, choices=TRAIN_TYPES)
    total_seats = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    amenities = models.JSONField(default=dict)
    image = models.ImageField(upload_to='trains/', null=True, blank=True)
    slug = models.SlugField(unique=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.name}-{self.number}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.number})"

    class Meta:
        ordering = ['name']

class Route(models.Model):
    train = models.ForeignKey(Train, on_delete=models.CASCADE, related_name='routes')
    source = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='route_sources')
    destination = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='route_destinations')
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    distance = models.PositiveIntegerField(help_text="Distance in kilometers")
    base_fare = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        unique_together = ['train', 'source', 'destination']
    
    def __str__(self):
        return f"{self.train.name}: {self.source.code} to {self.destination.code}"

class Schedule(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='schedules')
    date = models.DateField()
    available_seats = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['route', 'date']
        ordering = ['date', 'route__departure_time']

    def __str__(self):
        return f"{self.route} - {self.date}"
