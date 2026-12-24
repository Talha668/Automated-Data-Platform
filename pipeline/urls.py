from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from pipeline.views import (
    CryptoPriceViewSet,
    PipelineExecutionLogViewSet,
    PipelineTriggerViewSet
)




# Create router and register viewsets
router = DefaultRouter()
router.register(r'crypto-prices', CryptoPriceViewSet, basename='crypto-price')
router.register(r'pipeline-logs', PipelineExecutionLogViewSet, basename='pipeline-log')
router.register(r'pipeline', PipelineTriggerViewSet, basename='pipeline')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),

    # Browsable API quthentication
    path('api-auth/', include('rest_framework.urls')),
]