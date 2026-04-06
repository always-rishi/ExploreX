from rest_framework import serializers
from core.models import Traveler, Destination, Expedition, RouteNode, Badge, Vendor, TravelerBadge

class TravelerSerializer(serializers.ModelSerializer):
    earned_badges = serializers.StringRelatedField(many=True, read_only=True)
    
    class Meta:
        model = Traveler
        fields = ['id', 'username', 'email', 'level', 'xp', 'green_score', 'streak_count', 'rank_title', 'earned_badges']

class DestinationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Destination
        fields = '__all__'

class RouteNodeSerializer(serializers.ModelSerializer):
    destination_details = DestinationSerializer(source='destination', read_only=True)
    
    class Meta:
        model = RouteNode
        fields = ['order', 'travel_time_from_prev', 'distance_from_prev', 'destination_details']

class ExpeditionSerializer(serializers.ModelSerializer):
    route = RouteNodeSerializer(source='routenode_set', many=True, read_only=True)
    
    class Meta:
        model = Expedition
        fields = ['id', 'name', 'style', 'budget', 'itinerary_json', 'total_co2_emission', 'final_eco_score', 'route']

class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = '__all__'

class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = '__all__'
