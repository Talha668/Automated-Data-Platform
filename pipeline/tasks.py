import pandas as pd
import requests
from celery import shared_task
from sqlalchemy import create_engine
import logging
from decouple import config





DB_URL = (
    f"postgresql+psycopg2://{config('DB_USER')}:{config('DB_PASSWORD')}"
    f"@{config('DB_HOST')}:{config('DB_PORT')}/{config('DB_NAME')}"
)

API_URL = config('COINGECKO_API_URL')


@shared_task
def fetch_and_clean_crypto_data():
    """
    This is a celery task. It runs in the background
    """
    logging.info("Starting data pipeline task...")

    # Extract
    response = requests.get(API_URL)
    raw_data = response.json()

    # Transform
    df = pd.DataFrame(raw_data)
    columns_to_keep = ['id', 'symbol', 'name', 'current_price', 'market_cap', 'last_updated']
    df = df[columns_to_keep]

    df['current_price'] = pd.to_numeric(df['current_price'], errors='coerce')
    df['market_cap'] = pd.to_numeric(df['market_cap'], errors='coerce')
    df['last_updated'] = pd.to_numeric(df['last_updated'], errors='coerce')

    df = df.dropna(subset=['name', 'current_prices'])
    df = df.drop_duplicates(subset=['id'], keep='first')
    df['market_cap'] = df['market_cap'].fillna(0)

    # Load
    engine = create_engine(DB_URL)

    # We use 'append' because we want to update the table not replace it
    df.to_sql(
        name='crypto_prices',
        con=engine,
        if_exists='append',
        index=False
    )   

    logging.info(f"Pipeline finished! Saved{len(df)} records.")
    return f"Success: {len(df)} records processed."