import logging
import os
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

backend_url = os.getenv(
    'backend_url', default="http://localhost:3030")
sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url',
    default="http://localhost:5050/")

TIMEOUT = 20


def get_request(endpoint, **kwargs):
    """GET an endpoint of the dealership API. Returns None on failure."""
    try:
        response = requests.get(
            backend_url + endpoint, params=kwargs, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as err:
        logger.error("GET %s failed: %s", endpoint, err)
        return None


def analyze_review_sentiments(text):
    """Return {"sentiment": ...} for a text, or None on failure."""
    # The analyzer takes the text as a single path segment
    text = quote(text.replace("/", " "), safe="")
    try:
        response = requests.get(
            sentiment_analyzer_url + "analyze/" + text, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as err:
        logger.error("Sentiment analysis failed: %s", err)
        return None


def post_review(data_dict):
    """Save a review through the dealership API. Raises on failure."""
    response = requests.post(
        backend_url + "/insert_review", json=data_dict, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()
