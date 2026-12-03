from django.contrib import admin
from django.urls import path
from pipeline.views import trigger_pipeline



urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/run-pipeline/', trigger_pipeline, name='run_pipeline'),
]