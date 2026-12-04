from django.core.management.base import BaseCommand
from pipeline.tasks import fetch_and_clean_crypto_data
import logging



class Command(BaseCommand):
    help = 'Run the data pipeline to fetch and clean crypto data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting pipeline via command...')

        # Call the celery task synchronously
        result = fetch_and_clean_crypto_data()

        self.stdout.write(self.style.SUCCESS(f'Pipeline completed: {result}'))