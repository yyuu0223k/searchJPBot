# notifySlack.py
import os
import json
import logging
import requests
import time
from dotenv import load_dotenv

load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
if not SLACK_WEBHOOK_URL:
    raise ValueError("SLACK_WEBHOOK_URL is not set in environment variables")

# Optionally adjust log level via environment or default
logging.basicConfig(level=logging.INFO)

def notify_slack(dtype: str, price: str, title: str, url: str) -> bool:
    """
    Send a Slack alert for a new job.
    Returns True if HTTP 200, otherwise False.
    """
    # Translate title if it contains Japanese text
  
    message = (
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} : <!channel>\n"
        f"*New ✨{dtype}✨ job found!* 🎉\n"
        f"*Price:* {price}\n"
        f"*Title:* {title}\n"
        f"*Link:* {url}"
    )
    
    # Add original Japanese title if it was translated
    # if original_title != title:
    #     message += f"\n*Original Title:* {original_title}"
    
    payload = {"text": message}
    try:
        resp = requests.post(
            SLACK_WEBHOOK_URL,
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=10
        )
        if resp.status_code == 200:
            print("✅ Slack notification sent")
            logging.info("✅ Slack notification sent")
            return True
        else:
            logging.error(f"❌ Slack notification failed: {resp.status_code}, {resp.text}")
            return False
    except requests.RequestException as e:
        logging.error(f"❌ Slack notification error: {e}")
        return False
