import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import Traveler, Destination, Expedition
from core.services.itinerary_engine import ItineraryEngine
from core.services.route_optimizer import RouteOptimizer
from core.services.sustainability_engine import SustainabilityEngine
from core.services.gamification_engine import GamificationEngine

def verify():
    print("--- 1. Testing Route Optimization (A*) ---")
    destinations = list(Destination.objects.all())
    optimizer = RouteOptimizer()
    optimized = optimizer.optimize_route(destinations)
    print(f"Original: {[d.name for d in destinations]}")
    print(f"Optimized: {[d.name for d in optimized]}")
    
    print("\n--- 2. Testing Itinerary Generation ---")
    engine = ItineraryEngine(style='adventure', max_work_hours=6.0)
    daily_plan = engine.generate_daily_plan(optimized)
    print(json.dumps(daily_plan, indent=2))
    
    print("\n--- 3. Testing Sustainability Engine ---")
    dist = 120.5 # km
    eco = SustainabilityEngine.calculate_impact(dist, mode="car")
    print(f"Car Impact (120km): {eco}")
    
    print("\n--- 4. Testing Gamification Engine ---")
    traveler = Traveler.objects.get(username='explorer_01')
    res = GamificationEngine.award_xp(traveler, {'visit_count': 3, 'hidden_bonus': True})
    print(f"XP Awarded: {res}")
    print(f"Traveler Status: Level {traveler.level}, Rank: {traveler.rank_title}")

if __name__ == "__main__":
    verify()
