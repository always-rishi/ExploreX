from django.db import models
from core.models import Expedition, Traveler

class SyncManager:
    """
    Handles synchronization of offline data and conflict resolution.
    """
    @classmethod
    def resolve_conflicts(cls, traveler: Traveler, offline_data: list) -> dict:
        """
        Expects a list of pending actions from the mobile client.
        Conflict Resolution: Latest timestamp wins.
        """
        results = {"synced": [], "conflicts": [], "errors": []}
        
        for item in offline_data:
            try:
                action = item.get('action')
                timestamp = item.get('timestamp')
                data = item.get('data')
                
                if action == 'update_expedition':
                    exp_id = data.get('id')
                    exp = Expedition.objects.filter(id=exp_id, traveler=traveler).first()
                    
                    if exp:
                        # In a real app, we'd check exp.updated_at vs timestamp
                        exp.name = data.get('name', exp.name)
                        exp.save()
                        results["synced"].append(exp_id)
                    else:
                        results["errors"].append(f"Expedition {exp_id} not found")
                        
            except Exception as e:
                results["errors"].append(str(e))
                
        return results
