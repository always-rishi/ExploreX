from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

class Traveler(AbstractUser):
    RANK_CHOICES = [
        ('pathfinder', 'Pathfinder'),
        ('trailblazer', 'Trailblazer'),
        ('explorer', 'Explorer'),
        ('voyager', 'Voyager'),
    ]
    
    level = models.PositiveIntegerField(default=1)
    xp = models.PositiveIntegerField(default=0)
    green_score = models.FloatField(default=0.0)
    streak_count = models.PositiveIntegerField(default=0)
    rank_title = models.CharField(max_length=50, choices=RANK_CHOICES, default='pathfinder')
    
    def __str__(self):
        return self.username

class Destination(models.Model):
    TYPE_CHOICES = [
        ('popular', 'Popular'),
        ('hidden', 'Hidden'),
        ('cultural', 'Cultural'),
        ('nature', 'Nature'),
    ]
    
    name = models.CharField(max_length=255)
    destination_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    latitude = models.FloatField()
    longitude = models.FloatField()
    eco_rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    crowd_level = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    visit_duration_hours = models.FloatField(default=2.0)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    def __str__(self):
        return self.name

class Expedition(models.Model):
    STYLE_CHOICES = [
        ('comfort', 'Comfort'),
        ('adventure', 'Adventure'),
    ]
    
    traveler = models.ForeignKey(Traveler, on_delete=models.CASCADE, related_name='expeditions')
    name = models.CharField(max_length=255, default="New Expedition")
    style = models.CharField(max_length=20, choices=STYLE_CHOICES, default='adventure')
    destinations = models.ManyToManyField(Destination, through='RouteNode')
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    start_date = models.DateField(auto_now_add=True)
    itinerary_json = models.JSONField(null=True, blank=True)
    total_co2_emission = models.FloatField(default=0.0)
    final_eco_score = models.FloatField(default=0.0)
    
    def __str__(self):
        return f"{self.traveler.username}'s {self.name}"

class RouteNode(models.Model):
    expedition = models.ForeignKey(Expedition, on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    order = models.PositiveIntegerField()
    travel_time_from_prev = models.FloatField(help_text="In minutes", default=0.0)
    distance_from_prev = models.FloatField(help_text="In kilometers", default=0.0)
    
    class Meta:
        ordering = ['order']
        unique_together = ('expedition', 'order')

class Badge(models.Model):
    TYPE_CHOICES = [
        ('eco', 'Eco Warrior'),
        ('explorer', 'Hidden Explorer'),
        ('culture', 'Culture Seeker'),
        ('frequent', 'Frequent Traveler'),
    ]
    
    name = models.CharField(max_length=100)
    badge_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    condition_logic = models.JSONField(help_text="Logic for awarding (e.g. {'trips': 5})")
    reward_xp = models.PositiveIntegerField(default=100)
    
    def __str__(self):
        return self.name

class TravelerBadge(models.Model):
    traveler = models.ForeignKey(Traveler, on_delete=models.CASCADE, related_name='earned_badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)

class Vendor(models.Model):
    TYPE_CHOICES = [
        ('homestay', 'Homestay'),
        ('food', 'Food'),
        ('guide', 'Guide'),
        ('shop', 'Shop'),
    ]
    
    name = models.CharField(max_length=255)
    vendor_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    latitude = models.FloatField()
    longitude = models.FloatField()
    price_range = models.CharField(max_length=10, help_text="e.g. $-$$$")
    contact_info = models.TextField()
    
    def __str__(self):
        return self.name
