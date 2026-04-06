from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from core.models import Traveler, Destination, Expedition, Badge, Vendor, RouteNode
from core.serializers import (
    TravelerSerializer, DestinationSerializer, ExpeditionSerializer, 
    BadgeSerializer, VendorSerializer
)
from core.services.itinerary_engine import ItineraryEngine
from core.services.route_optimizer import RouteOptimizer
from core.services.sustainability_engine import SustainabilityEngine
from core.services.gamification_engine import GamificationEngine

class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.all()
    serializer_class = ExpeditionSerializer

    @action(detail=False, methods=['post'])
    def generate(self, request):
        """
        Main intelligence endpoint: Generates itinerary, optimizes route, calculates green score.
        """
        destination_ids = request.data.get('destination_ids', [])
        style = request.data.get('style', 'adventure')
        budget = request.data.get('budget', 1000)
        
        destinations = Destination.objects.filter(id__in=destination_ids)
        if not destinations:
            return Response({"error": "No destinations found"}, status=status.HTTP_400_BAD_REQUEST)
            
        # 1. Optimize Route (A*)
        optimizer = RouteOptimizer()
        optimized_nodes = optimizer.optimize_route(list(destinations))
        
        # 2. Plan Daily Itinerary
        engine = ItineraryEngine(style=style)
        daily_plan = engine.generate_daily_plan(optimized_nodes)
        
        # 3. Calculate Sustainability Score
        # For simplicity, calculate total distance based on haversine between nodes
        total_dist = 0
        for i in range(len(optimized_nodes)-1):
            total_dist += optimizer._calculate_cost(optimized_nodes[i], optimized_nodes[i+1])
            
        eco_data = SustainabilityEngine.calculate_impact(total_dist, mode="car")
        
        # 4. Create Expedition Record
        expedition = Expedition.objects.create(
            traveler=request.user,
            style=style,
            budget=budget,
            itinerary_json={"days": daily_plan, "eco_metrics": eco_data},
            total_co2_emission=eco_data['total_co2'],
            final_eco_score=eco_data['eco_score']
        )
        
        # 5. Save Route Nodes
        for idx, node in enumerate(optimized_nodes):
            RouteNode.objects.create(
                expedition=expedition,
                destination=node,
                order=idx
            )
            
        return Response(ExpeditionSerializer(expedition).data, status=status.HTTP_201_CREATED)

class TravelerProfileViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TravelerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Traveler.objects.filter(id=self.request.user.id)

    @action(detail=False, methods=['get'])
    def gamification_status(self, request):
        traveler = request.user
        awarded_badges = GamificationEngine.check_badges(traveler)
        serializer = self.get_serializer(traveler)
        data = serializer.data
        data['new_badges'] = awarded_badges
        return Response(data)

class ExploreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Destination.objects.all()
    serializer_class = DestinationSerializer

    @action(detail=False, methods=['get'])
    def hidden_places(self, request):
        hidden = Destination.objects.filter(destination_type='hidden')
        serializer = self.get_serializer(hidden, many=True)
        return Response(serializer.data)

class VendorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Vendor.objects.all()
    serializer_class = VendorSerializer
