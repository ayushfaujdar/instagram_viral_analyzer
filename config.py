"""
Configuration module for Instagram Viral Fashion Analyzer.
Handles environment variables and default settings.
"""

import os

# Instagram credentials (optional - for authenticated scraping)
INSTAGRAM_USERNAME = os.environ.get("INSTAGRAM_USERNAME", "")
INSTAGRAM_PASSWORD = os.environ.get("INSTAGRAM_PASSWORD", "")

# Gemini API key (required)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# Gemini model to use
GEMINI_MODEL = "gemini-2.5-flash"

# Fashion hashtags to track
FASHION_HASHTAGS = [
    "fashion",
    "streetstyle",
    "outfitinspo",
    "fashionreels",
    "fashionblogger",
]

# Scraping settings
POSTS_PER_HASHTAG = 30  # Number of recent posts to fetch per hashtag
DAYS_LOOKBACK = 7  # Only consider posts from the last N days
TOP_N_POSTS = 5  # Number of top viral posts to include in the report

# Rate limiting
REQUEST_DELAY_SECONDS = 2  # Delay between requests to avoid rate limits
MAX_RETRIES = 3  # Maximum retries on failure
