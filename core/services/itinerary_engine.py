import math
from typing import List, Dict, Any
from core.models import Destination

class ItineraryEngine:
    def __init__(self, style: str = 'adventure', max_work_hours: float = 8.0):
        self.style = style
        self.max_work_hours = max_work_hours # Travel + Visit time per day
        self.visit_density = 1.5 if style == 'adventure' else 0.8 # Multiplier for destinations per day

    def generate_daily_plan(self, selected_destinations: List[Destination]) -> List[Dict[str, Any]]:
        """
        Groups destinations into days based on proximity and time constraints.
        """
        # Simple clustering by nearby lat/lng for now (Geographic proximity)
        # In production, we'd use a more advanced clustering algorithm like K-Means
        
        days = []
        remaining = sorted(selected_destinations, key=lambda d: (d.latitude, d.longitude))
        
        day_count = 1
        while remaining:
            current_day_destinations = []
            total_time = 0.0
            
            # Start with the first available destination
            start_node = remaining.pop(0)
            current_day_destinations.append(start_node)
            total_time += start_node.visit_duration_hours
            
            # Look for nearby destinations that fit in the day
            i = 0
            while i < len(remaining) and total_time < self.max_work_hours:
                next_node = remaining[i]
                # Estimate travel time (simple haversine fallback proxy for clustering)
                travel_est = self._estimate_travel_time(current_day_destinations[-1], next_node)
                
                if total_time + travel_est + next_node.visit_duration_hours <= self.max_work_hours:
                    current_day_destinations.append(remaining.pop(i))
                    total_time += travel_est + next_node.visit_duration_hours
                else:
                    i += 1
            
            days.append({
                "day": day_count,
                "destinations": [d.name for d in current_day_destinations],
                "total_time": round(total_time, 2),
                "style": self.style
            })
            day_count += 1
            
        return days

    def _estimate_travel_time(self, d1, d2) -> float:
        # Fallback: Haversine distance in km / avg speed (40km/h)
        R = 6371
        phi1, phi2 = math.radians(d1.latitude), math.radians(d2.latitude)
        dphi = math.radians(d2.latitude - d1.latitude)
        dlambda = math.radians(d2.longitude - d1.longitude)
        
        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        
        return distance / 40.0 # Return hours
