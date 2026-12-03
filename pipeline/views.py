from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .tasks import fetch_and_clean_crypto_data



@api_view(['POST'])
def trigger_pipeline(request):
    """
    This endpoint triggers the celery task and returns immediately.
    """

    # .delay() sends the task to redis/celery to run in the background
    task = fetch_and_clean_crypto_data.delay()

    return Response({
        "message": "Pipeline started in background!",
        "tasks_id": task.id
    }, status=status.HTTP_202_ACCEPTED)