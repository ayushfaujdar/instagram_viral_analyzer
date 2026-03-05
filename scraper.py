"""
Instagram scraper module using Instaloader.
Scrapes fashion posts from Instagram hashtags.
"""

import time
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

import instaloader

import config

logger = logging.getLogger(__name__)


def create_instaloader_instance() -> instaloader.Instaloader:
    """Create and configure an Instaloader instance."""
    loader = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False,
        quiet=True,
    )

    # Login if credentials are available
    if config.INSTAGRAM_USERNAME and config.INSTAGRAM_PASSWORD:
        try:
            loader.login(config.INSTAGRAM_USERNAME, config.INSTAGRAM_PASSWORD)
            logger.info("Logged in as %s", config.INSTAGRAM_USERNAME)
        except instaloader.exceptions.InstaloaderException as e:
            logger.warning("Login failed: %s. Continuing without authentication.", e)

    return loader


def extract_post_data(post: instaloader.Post) -> dict:
    """Extract relevant data from an Instagram post."""
    try:
        caption = post.caption if post.caption else ""
        hashtags = post.caption_hashtags if post.caption_hashtags else []
        likes = post.likes if post.likes else 0
        comments = post.comments if post.comments else 0
        view_count = post.video_view_count if post.is_video and post.video_view_count else 0
        media_type = "reel" if post.is_video else "image"
        posting_time = post.date_utc.strftime("%Y-%m-%d %H:%M:%S UTC")
        owner_username = post.owner_username if post.owner_username else "unknown"
        shortcode = post.shortcode if post.shortcode else ""

        return {
            "username": owner_username,
            "shortcode": shortcode,
            "url": f"https://www.instagram.com/p/{shortcode}/",
            "caption": caption,
            "likes": likes,
            "comments": comments,
            "views": view_count,
            "hashtags": hashtags,
            "posting_time": posting_time,
            "media_type": media_type,
        }
    except Exception as e:
        logger.error("Error extracting post data: %s", e)
        return None


def scrape_hashtag_posts(
    loader: instaloader.Instaloader,
    hashtag: str,
    max_posts: int,
    cutoff_date: datetime,
) -> list[dict]:
    """Scrape posts from a specific hashtag."""
    posts_data = []
    logger.info("Scraping hashtag #%s ...", hashtag)

    try:
        hashtag_obj = instaloader.Hashtag.from_name(loader.context, hashtag)
        post_count = 0

        for post in hashtag_obj.get_posts():
            if post_count >= max_posts:
                break

            # Skip posts older than the cutoff date
            if post.date_utc < cutoff_date:
                logger.debug("Skipping old post from %s", post.date_utc)
                # Posts are generally in reverse chronological order,
                # but we don't break here because ordering isn't guaranteed
                post_count += 1
                continue

            post_data = extract_post_data(post)
            if post_data:
                post_data["source_hashtag"] = hashtag
                posts_data.append(post_data)
                logger.debug(
                    "Collected post from @%s (likes: %d)",
                    post_data["username"],
                    post_data["likes"],
                )

            post_count += 1
            time.sleep(config.REQUEST_DELAY_SECONDS)

    except instaloader.exceptions.InstaloaderException as e:
        logger.error("Error scraping hashtag #%s: %s", hashtag, e)
    except Exception as e:
        logger.error("Unexpected error scraping hashtag #%s: %s", hashtag, e)

    logger.info("Collected %d posts from #%s", len(posts_data), hashtag)
    return posts_data


def scrape_instagram_posts(
    hashtags: Optional[list[str]] = None,
) -> list[dict]:
    """
    Main scraping function. Scrapes posts from configured fashion hashtags.

    Args:
        hashtags: List of hashtags to scrape. Defaults to config.FASHION_HASHTAGS.

    Returns:
        List of post data dictionaries.
    """
    if hashtags is None:
        hashtags = config.FASHION_HASHTAGS

    cutoff_date = datetime.now(timezone.utc) - timedelta(days=config.DAYS_LOOKBACK)
    # Make cutoff_date offset-naive for comparison with Instaloader dates
    cutoff_date = cutoff_date.replace(tzinfo=None)

    loader = create_instaloader_instance()
    all_posts = []

    for hashtag in hashtags:
        retries = 0
        while retries < config.MAX_RETRIES:
            try:
                posts = scrape_hashtag_posts(
                    loader, hashtag, config.POSTS_PER_HASHTAG, cutoff_date
                )
                all_posts.extend(posts)
                break
            except Exception as e:
                retries += 1
                logger.warning(
                    "Retry %d/%d for hashtag #%s: %s",
                    retries,
                    config.MAX_RETRIES,
                    hashtag,
                    e,
                )
                time.sleep(config.REQUEST_DELAY_SECONDS * retries)

        # Small delay between hashtags to avoid rate limiting
        time.sleep(config.REQUEST_DELAY_SECONDS)

    # Deduplicate posts by shortcode
    seen_shortcodes = set()
    unique_posts = []
    for post in all_posts:
        if post["shortcode"] not in seen_shortcodes:
            seen_shortcodes.add(post["shortcode"])
            unique_posts.append(post)

    logger.info(
        "Total unique posts collected: %d (from %d total)",
        len(unique_posts),
        len(all_posts),
    )
    return unique_posts


def get_sample_data() -> list[dict]:
    """
    Return sample data for testing/demo when scraping is not available.
    This allows the system to work end-to-end without live Instagram access.
    """
    return [
        {
            "username": "fashiongirl",
            "shortcode": "ABC123",
            "url": "https://www.instagram.com/p/ABC123/",
            "caption": "Obsessed with this look! Minimal vibes only. Drop a heart if you agree! #fashion #streetstyle #outfitinspo #ootd",
            "likes": 125000,
            "comments": 4100,
            "views": 1200000,
            "hashtags": ["fashion", "streetstyle", "outfitinspo", "ootd"],
            "posting_time": "2026-03-02 14:30:00 UTC",
            "media_type": "reel",
            "source_hashtag": "fashion",
        },
        {
            "username": "streetstyle_king",
            "shortcode": "DEF456",
            "url": "https://www.instagram.com/p/DEF456/",
            "caption": "When the fit hits different. New era streetwear dropping soon. Who's ready? #streetstyle #fashionblogger #mensfashion",
            "likes": 98000,
            "comments": 3200,
            "views": 890000,
            "hashtags": ["streetstyle", "fashionblogger", "mensfashion"],
            "posting_time": "2026-03-03 09:15:00 UTC",
            "media_type": "reel",
            "source_hashtag": "streetstyle",
        },
        {
            "username": "luxe_fashion_daily",
            "shortcode": "GHI789",
            "url": "https://www.instagram.com/p/GHI789/",
            "caption": "Paris Fashion Week is giving everything this year. This outfit breakdown is a MUST watch. Save for later! #fashion #fashionreels #pfw #luxuryfashion",
            "likes": 156000,
            "comments": 5600,
            "views": 2100000,
            "hashtags": ["fashion", "fashionreels", "pfw", "luxuryfashion"],
            "posting_time": "2026-03-01 18:00:00 UTC",
            "media_type": "reel",
            "source_hashtag": "fashionreels",
        },
        {
            "username": "outfit_curator",
            "shortcode": "JKL012",
            "url": "https://www.instagram.com/p/JKL012/",
            "caption": "5 ways to style a blazer this spring. Which one is your favorite? Comment below! #outfitinspo #fashionblogger #springfashion #blazerstyle",
            "likes": 87000,
            "comments": 6200,
            "views": 750000,
            "hashtags": ["outfitinspo", "fashionblogger", "springfashion", "blazerstyle"],
            "posting_time": "2026-03-04 11:45:00 UTC",
            "media_type": "reel",
            "source_hashtag": "outfitinspo",
        },
        {
            "username": "thrift_queen",
            "shortcode": "MNO345",
            "url": "https://www.instagram.com/p/MNO345/",
            "caption": "Turned a $5 thrift find into THIS. The power of styling! Full video on my page. #fashion #thriftflip #sustainablefashion #outfitinspo",
            "likes": 210000,
            "comments": 8900,
            "views": 3500000,
            "hashtags": ["fashion", "thriftflip", "sustainablefashion", "outfitinspo"],
            "posting_time": "2026-03-03 16:20:00 UTC",
            "media_type": "reel",
            "source_hashtag": "fashion",
        },
        {
            "username": "color_block_style",
            "shortcode": "PQR678",
            "url": "https://www.instagram.com/p/PQR678/",
            "caption": "Color blocking is back and I'm here for it. Bold colors only! #fashion #streetstyle #colorblocking",
            "likes": 45000,
            "comments": 1800,
            "views": 320000,
            "hashtags": ["fashion", "streetstyle", "colorblocking"],
            "posting_time": "2026-03-02 08:00:00 UTC",
            "media_type": "image",
            "source_hashtag": "streetstyle",
        },
        {
            "username": "vintage_vibes_co",
            "shortcode": "STU901",
            "url": "https://www.instagram.com/p/STU901/",
            "caption": "Y2K is not dead. Vintage meets modern. This look is everything! Save & share! #fashionreels #y2kfashion #vintagestyle",
            "likes": 67000,
            "comments": 2400,
            "views": 560000,
            "hashtags": ["fashionreels", "y2kfashion", "vintagestyle"],
            "posting_time": "2026-03-04 20:10:00 UTC",
            "media_type": "reel",
            "source_hashtag": "fashionreels",
        },
        {
            "username": "minimal_chic_",
            "shortcode": "VWX234",
            "url": "https://www.instagram.com/p/VWX234/",
            "caption": "Less is more. The capsule wardrobe starter pack. Swipe for all 10 pieces. #fashion #minimalistfashion #capsulewardrobe #outfitinspo",
            "likes": 73000,
            "comments": 3100,
            "views": 0,
            "hashtags": ["fashion", "minimalistfashion", "capsulewardrobe", "outfitinspo"],
            "posting_time": "2026-03-01 13:30:00 UTC",
            "media_type": "image",
            "source_hashtag": "fashion",
        },
    ]
