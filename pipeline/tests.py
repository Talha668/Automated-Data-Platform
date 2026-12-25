import pandas as pd
import requests
from celery import shared_task
from sqlalchemy import create_engine
from decouple import config
from django.utils import timezone
import logging
from .models import PipelineExecutionLog

# Load from .env
DB_URL=(
    f"postgresql+psycopg2://{config('DB_USER')}:{config('DB_PASSWORD')}"
    f"@{config('DB_HOST')}:{config('DB_PORT')}/{config('DB_NAME')}"
)
API_URL = config('COINGECKO_API_URL')







@shared_task(bind=True)
def fetch_and_clean_crypto_data(self):
    """
    Celery task to fetch and clean crypto data.
    Now includes execution logging.
    """
    task_id = self.request.id
    logging_info = (f"Starting data pipeline task {task_id}...")

    # Create execution log
    log = PipelineExecutionLog.objects.create(
        task_id=task_id,
        status='running'
    )

    try:
        # Extract
        response = requests.get(API_URL)
        response.raise_for_status()
        raw_data = response.json()

        # Transform
        df = pd.DataFrame(raw_data)
        columns_to_keep = ['id', 'name', 'current_price', 'market_cap', 'last_updated']
        df = df[columns_to_keep]

        df['current_price'] = pd.to_numeric(df['current_price'], errors='coerce')
        df['market_cap'] = pd.to_numeric(df['market_cap'], errors='coerce')
        df['last_updated'] = pd.to_numeric(df['last_updated'], errors='coerce')

        df = df.dropna(subset=['name', 'current_price'])
        df = df.drop_duplicates(subset=['id'], keep='first')
        df['market_cap'] = df['market_cap'].fillna(0)

        records_count = len(df)

        # Load
        engine = create_engine(DB_URL)
        df.to_sql(
            name='crypto_prices',
            con=engine,
            if_exists='append',
            index=False
        )

        # Update log with success
        log.status = 'success'
        log.records_processed = records_count
        log.completed_at = timezone.now()
        log.save()

        logging_info(f"Pipeline finished! Saved {records_count} records.")
        return f"Success: {records_count} records processed."

    except Exception as e:
        # Update log with failure
        log.status = 'failed'
        log.error_message = str(e)
        log.completed_at = timezone.now()
        log.save()

        logging.error(f"Pipeline failed: {str(e)}")
        raise