# myapp/cron.py
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def my_scheduled_job():
    logger.info(f"My scheduled job ran at {datetime.now()}")
    # Your task logic here

