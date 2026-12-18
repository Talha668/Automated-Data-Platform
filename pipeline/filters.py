import django_filters
from .models import CryptoPrice, PipelineExecutionLog





class CryptoPriceFilter(django_filters.FilterSet):
    """
    Filters for cryptocurrency price data.
    """
    symbol = django_filters.CharFilter(lookup_expr='iexact')
    name = django_filters.CharFilter(lookup_expr='icontains')
    min_price = django_filters.NumberFilter(field_name='current_price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='current_price', lookup_expr='lte')
    min_market_cap = django_filters.NumberFilter(field_name='market_cap', lookup_expr='gte')
    updated_after = django_filters.DateTimeFilter(field_name='last_updated', lookup_expr='gte')
    updated_before = django_filters.DateTimeFilter(field_name='last_updated', lookup_expr='lte')

    class Meta:
        model = CryptoPrice
        fields =['symbol', 'name', 'min_price', 'max_price',
                 'min_market_cap', 'updated_after', 'updated_before']


class PipelineExecutionLogFilter(django_filters.FilterSet):
    """
    Filters for pipeline execution log
    """
    status = django_filters.ChoiceFilter(choices=PipelineExecutionLog.STATUS_CHOICES)
    started_after = django_filters.DateTimeFilter(field_name='started_at', lookup_expr='gte')
    started_before = django_filters.DateTimeFilter(field_name='started_at', lookup_expr='lte')

    class Meta:
        model = PipelineExecutionLog
        fields = ['status', 'started_after', 'started_before']