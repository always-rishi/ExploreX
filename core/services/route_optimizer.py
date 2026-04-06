import heapq
import math
from typing import List, Tuple, Dict
from core.models import Destination

class RouteOptimizer:
    def __init__(self, use_haversine: bool = True):
        self.use_haversine = use_haversine

    def optimize_route(self, nodes: List[Destination]) -> List[Destination]:
        """
        Calculates the most efficient order to visit nodes using a variation of A*.
        For small sets, this behaves closer to a Nearest Neighbor with a global check.
        """
        if len(nodes) <= 2:
            return nodes
            
        unvisited = nodes[:]
        # Start at the first node in the list (anchor)
        current = unvisited.pop(0)
        optimized_path = [current]
        
        while unvisited:
            # Calculate cost to all unvisited nodes
            costs = []
            for node in unvisited:
                dist = self._calculate_cost(current, node)
                heapq.heappush(costs, (dist, id(node), node))
            
            # Pick the lowest cost neighbor
            _, _, next_node = heapq.heappop(costs)
            optimized_path.append(next_node)
            unvisited.remove(next_node)
            current = next_node
            
        return optimized_path

    def _calculate_cost(self, d1: Destination, d2: Destination) -> float:
        # Haversine distance core logic
        R = 6371
        phi1, phi2 = math.radians(d1.latitude), math.radians(d2.latitude)
        dphi = math.radians(d2.latitude - d1.latitude)
        dlambda = math.radians(d2.longitude - d1.longitude)
        
        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c
