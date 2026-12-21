from rest_framework import serializers
from .models import CryptoPrice, PipelineExecutionLog







class CryptoPriceSerializer(serializers.ModelSerializer):
    """
    Serializer for cryptocurrency price data.
    """
    price_change_24h = serializers.SerializerMethodField()

    class Meta:
        model = CryptoPrice
        fields = [
            'id', 'symbol', 'name', 'current_price',
            'market_cap', 'last_updated', 'price_change_24h'
        ]
        read_only_fields = fields

    def get_price_change_24h(self, obj):
        """
        Calculate 24-hour price change if we have historical data.
        For now return none (will enhance this later if needed).
        """ 
        return None


class CryptoPriceListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for list views (faster reponse).
    """
    class Meta:
        model = CryptoPrice
        fields = ['id', 'symbol', 'name', 'current_price', 'market_cap']


class PipelineExecutionLogSerializer(serializers.ModelSerializer):
    """
    Serializer for pipeline execution logs.
    """
    duration_seconds = serializers.SerializerMethodField()

    class Meta:
        model = PipelineExecutionLog
        fields = [
            'task_id', 'status', 'records_processed', 'error_message',
            'started_at', 'completed_at', 'duration_seconds'
        ]
        read_only_fields = fields

    def get_duration_seconds(self, obj):
        """Calculate execuation duration in seconds."""
        if obj.completed_at and obj.started_at:
            duration = obj.completed_at - obj.started_at
            return duration.total_seconds()
        return None