import schedule
import time
import httpx
import os
import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

API_URL = os.getenv("API_URL", "http://api:8000/messages")


def post_a_message():
    """Post a message to the API"""
    message = f"Worker heartbeat at {time.strftime('%Y-%m-%d %H:%M:%S')}"

    try:
        response = httpx.post(API_URL, json={"content": message}, timeout=10.0)
        response.raise_for_status()
        logger.info(f"Successfully posted: {message}")
        logger.info(f"API response: {response.json()}")
    except httpx.RequestError as e:
        logger.error(f"Failed to reach API: {e}")
    except httpx.HTTPStatusError as e:
        logging.error(
            f"API returned error: {e.response.status_code} - {e.response.text}"
        )


def run_scheduler():
    """Run it"""
    schedule.every(1).minutes.do(post_a_message)

    logger.info("Worker started. Schedule every 1 minute")
    logger.info(f"Target API: {API_URL}")

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":

    logger.info("Starting...")
    print("Starting!")

    run_scheduler()
