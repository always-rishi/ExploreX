import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import Traveler, Destination, Badge, Vendor

def seed():
    # 1. Create Traveler
    if not Traveler.objects.filter(username='explorer_01').exists():
        Traveler.objects.create_user(username='explorer_01', password='password123', email='explorer@explorex.com')
        print("Created Traveler: explorer_01")
    
    # 2. Create Destinations
    destinations = [
        {"name": "Hidden Waterfall", "destination_type": "hidden", "latitude": 12.9716, "longitude": 77.5946, "eco_rating": 5, "crowd_level": 1},
        {"name": "Ancient Temple", "destination_type": "cultural", "latitude": 12.9352, "longitude": 77.6245, "eco_rating": 4, "crowd_level": 3},
        {"name": "Lush Forest Trail", "destination_type": "nature", "latitude": 13.0489, "longitude": 77.6101, "eco_rating": 5, "crowd_level": 2},
        {"name": "City Square", "destination_type": "popular", "latitude": 12.9724, "longitude": 77.5806, "eco_rating": 2, "crowd_level": 5},
    ]
    
    for d in destinations:
        Destination.objects.get_or_create(**d)
    print(f"Seeded {len(destinations)} destinations.")
    
    # 3. Create Badges
    badges = [
        {"name": "Eco Warrior", "badge_type": "eco", "condition_logic": {"total_eco": 80}, "reward_xp": 200},
        {"name": "Hidden Explorer", "badge_type": "explorer", "condition_logic": {"hidden_trips": 3}, "reward_xp": 300},
    ]
    for b in badges:
        Badge.objects.get_or_create(**b)
    print("Seeded Badges.")

if __name__ == "__main__":
    seed()
