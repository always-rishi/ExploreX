from typing import Dict, Any

class SustainabilityEngine:
    # Transport factors: KG CO2 per KM
    FACTORS = {
        "flight": 10.0,
        "car": 6.0,
        "bus": 3.0,
        "train": 1.0,
        "default": 5.0
    }
    
    @classmethod
    def calculate_impact(cls, distance_km: float, mode: str = "car") -> Dict[str, Any]:
        factor = cls.FACTORS.get(mode.lower(), cls.FACTORS["default"])
        co2 = distance_km * factor
        
        # Normalize score to 0-100 (Inverted: higher score = lower footprint)
        # Max reasonable distance per segment ~500km with factor 10 = 5000
        # Score = max(0, 100 - (co2 / 50))
        eco_score = max(0.0, 100.0 - (co2 / 50.0))
        
        feedback = "Outstanding eco-friendly journey!" if eco_score > 80 else \
                   "Good balance. Consider a train for higher score." if eco_score > 50 else \
                   "Consider greener transport to improve your impact."
        
        return {
            "total_co2": round(co2, 2),
            "eco_score": round(eco_score, 1),
            "feedback": feedback,
            "greener_suggestion": "Switch to Train" if mode != "train" else "Walk more destinations"
        }
