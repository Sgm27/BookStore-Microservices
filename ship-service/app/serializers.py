from rest_framework import serializers
from .models import Shipment

class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = '__all__'
        read_only_fields = ['tracking_code']

class ShipmentStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['pending', 'shipped', 'delivered'])
