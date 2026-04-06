from typing import Dict, List
from django.db.models import Sum
from core.models import Traveler, Expedition, Badge, TravelerBadge

class GamificationEngine:
    LEVEL_THRESHOLDS = {
        1: 0,
        2: 100,
        3: 250,
        4: 600,
        5: 1200
    }
    
    RANKS = ["Pathfinder", "Trailblazer", "Explorer", "Voyager"]

    @classmethod
    def award_xp(cls, traveler: Traveler, categories: Dict[str, int]) -> Dict[str, Any]:
        """
        Awards XP and checks for level ups.
        categories: {'visit': 1, 'hidden_bonus': True, 'eco_bonus': True}
        """
        base_xp = 50 * categories.get('visit_count', 1)
        
        if categories.get('hidden_bonus'):
            base_xp *= 1.5
        if categories.get('eco_bonus'):
            base_xp *= 1.3
            
        traveler.xp += int(base_xp)
        
        # Check level up
        new_level = traveler.level
        for lvl, threshold in sorted(cls.LEVEL_THRESHOLDS.items(), reverse=True):
            if traveler.xp >= threshold:
                new_level = lvl
                break
        
        level_up = new_level > traveler.level
        traveler.level = new_level
        
        # Update Rank
        rank_idx = min(len(cls.RANKS) - 1, (new_level - 1) // 1) # simple scaling
        traveler.rank_title = cls.RANKS[rank_idx].lower()
        
        traveler.save()
        
        return {
            "awarded_xp": int(base_xp),
            "current_xp": traveler.xp,
            "level": traveler.level,
            "level_up": level_up,
            "rank": traveler.rank_title
        }

    @classmethod
    def check_badges(cls, traveler: Traveler):
        """
        Evaluates conditions for badges and awards them.
        """
        available_badges = Badge.objects.exclude(id__in=traveler.earned_badges.values_list('badge_id', flat=True))
        awarded = []
        
        for badge in available_badges:
            # Simple condition check - e.g. trips_count, total_eco
            res = cls._evaluate_condition(traveler, badge.condition_logic)
            if res:
                TravelerBadge.objects.create(traveler=traveler, badge=badge)
                awarded.append(badge.name)
                
        return awarded

    @staticmethod
    def _evaluate_condition(traveler, logic: Dict) -> bool:
        if 'trips_count' in logic:
            return traveler.expeditions.count() >= logic['trips_count']
        if 'total_xp' in logic:
            return traveler.xp >= logic['total_xp']
        return False
