import googlemaps
import os
from typing import Dict, Tuple

class MappingService:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GOOGLE_MAPS_API_KEY')
        self.client = googlemaps.Client(key=self.api_key) if self.api_key else None

    def get_distance_matrix(self, origins: list, destinations: list) -> Dict:
        """
        Fetches distance and time between multiple points.
        """
        if not self.client:
            return None # Fallback logic handled in caller
            
        try:
            return self.client.distance_matrix(origins, destinations, mode="driving")
        except Exception as e:
            print(f"Maps API Error: {e}")
            return None

    def get_pairwise_data(self, origin_coords: Tuple[float, float], dest_coords: Tuple[float, float]) -> Dict:
        """
        Simplified pairwise distance fetch.
        """
        if not self.client:
            return {"distance": 0, "duration": 0, "fallback": True}
            
        try:
            res = self.client.directions(origin_coords, dest_coords, mode="driving")
            if res:
                leg = res[0]['legs'][0]
                return {
                    "distance": leg['distance']['value'] / 1000.0, # km
                    "duration": leg['duration']['value'] / 60.0, # min
                    "fallback": False
                }
        except Exception:
            pass
            
        return {"distance": 0, "duration": 0, "fallback": True}
