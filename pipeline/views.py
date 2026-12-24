from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils import timezone
from .models import CryptoPrice, PipelineExecutionLog
from .serializers import (
    CryptoPriceSerializer,
    CryptoPriceListSerializer,
    PipelineExecutionLogSerializer
)
from .filters import CryptoPriceFilter, PipelineExecutionLogFilter
from .tasks import fetch_and_clean_crypto_data







class CryptoPriceViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing cryptocurrency price data.

    list: Return a list of all crypto prices with pagination.
    retreive: Return a specific crypto price by ID.
    latest: Return the most recent prices for all the cryptocurrencies.
    top_gainers: Return cryptocurrencies with the highest market cap.
    """
    queryset = CryptoPrice.objects.all()
    filterset_class = CryptoPriceFilter
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['name', 'symbol']
    ordering_fields = ['current_price', 'market_cap', 'last_updated', 'name']
    ordering = ['-last_updated', '-market_cap']

    def get_serializer_class(self):
        if self.action == 'list':
            return CryptoPriceListSerializer
        return CryptoPriceSerializer

    @action(detail=False, methods=['get'])
    def latest(self, request):
        """
        Get the latest price for each crytpcurrency.
        Returns only the most recent record for each unique crypto ID.
        """
        # Get unique IDs with their latest timestamps
        latest_ids = CryptoPrice.objects.values('id').annotate(
            latest_update=models.Max('last_updated')
        )

        # Fetch the actual records
        from django.db.models import Q
        query = Q()
        for item in latest_ids:
            query |= Q(id=item['id'], last_updated=item['latest_update'])

        latest_prices = CryptoPrice.objects.filter(query).order_by('-market_cap')[:50]

        serializer = CryptoPriceSerializer(latest_prices, many=True)
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        })

    @action(detail=False, methods=['get'])
    def top_by_market_cap(self, request):
        """
        Get top cryptocurrencies by market cap.
        query param: list (default: 10)
        """   
        limit = int(request.query_params.get('limit', 10))
        top_cryptos = CryptoPrice.objects.order_by('-market_cap')[:limit]

        serializer = CryptoPriceSerializer(top_cryptos, many=True)
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        })


class PipelineExecutionLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing pipeline logs.
    Useful for monitorung and debugging pipeline runs.
    """   
    queryset = PipelineExecutionLog.objects.all()
    serializer_class = PipelineExecutionLogSerializer
    filterset_class = PipelineExecutionLogFilter

    @action(detail=False, models=['get'])
    def recent(self, request):
        """Get the 10 most recent pipeline executions."""
        recent_logs = self.queryset[:10]
        serializer = self.get_serializer(recent_logs, many=True)
        return Response(serializer.data)

    @action(detail=False, models=['get'])
    def stats(self, request):
        """Get pipeline execution statistics."""
        total_runs = PipelineExecutionLog.objects.count()
        successful_runs = PipelineExecutionLog.objects.filter(status='success').count()
        failed_runs = PipelineExecutionLog.objects.filter(status='failed').count()
        running_runs = PipelineExecutionLog.objects.filter(status='running').count()

        return Response({
            'total_runs': total_runs,
            'successful_runs': successful_runs,
            'failed_runs': failed_runs,
            'running_runs': running_runs,
            'suucess_rate': f"{(successful_runs / total_runs * 100):.2f}%" if total_runs > 0 else "0%"
        })


class PipelineTriggerViewSet(viewsets.ViewSet):
    """
    ViewSet for triggering pipeline execution.
    """

    @action(detail=False, methods=['get'])
    def trigger(self, request):
        """
        Trigger the data pipeline to run the background.
        Returns the task ID for tracking.
        """
        try:
            # Create execution log
            task = fetch_and_clean_crypto_data.delay()

            log = PipelineExecutionLog.objects.create(
                task_id=task.id,
                status='running'
            )

            return Response({
                'message': 'Pipeline triggered successfully',
                'task_id': task.id,
                'status': 'running'
            }, status=status.HTTP_202_ACCEPTED)

        except Exception as e:
            return Response({
                'error': 'Failed to trigger pipeline',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)