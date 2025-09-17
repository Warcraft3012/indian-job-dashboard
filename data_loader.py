import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class DataLoader:
    """
    Loads and preprocesses the Indian job market dataset.
    """

    def __init__(self, path='indian_job_market_dataset.csv'):
        self.path = path

    def load(self):
        df = pd.read_csv(self.path)
        df['posted_date'] = pd.to_datetime(df['posted_date'])
        df['year'] = df['posted_date'].dt.year
        df['month'] = df['posted_date'].dt.month
        df['quarter'] = df['posted_date'].dt.quarter
        df['day_of_week'] = df['posted_date'].dt.day_name()
        df['is_weekend'] = df['posted_date'].dt.dayofweek>=5
        return df
