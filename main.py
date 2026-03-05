"""
Instagram Viral Fashion Content Analyzer - Main Pipeline

This script orchestrates the full pipeline:
1. Scrape Instagram fashion posts (or use sample data)
2. Calculate viral scores
3. Select top posts
4. Send data to Gemini 2.5 for analysis
5. Generate WhatsApp-style report
6. Print the formatted message output
"""

import argparse
import logging
import sys

from scraper import scrape_instagram_posts, get_sample_data
from viral_scoring import calculate_viral_scores, select_top_posts
from gemini_analysis import send_data_to_gemini
from report_generator import generate_report, print_whatsapp_message

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_pipeline(use_sample_data: bool = False) -> None:
    """
    Run the full Instagram viral fashion content analysis pipeline.

    Args:
        use_sample_data: If True, use sample data instead of live scraping.
    """
    logger.info("=" * 60)
    logger.info("Instagram Viral Fashion Content Analyzer")
    logger.info("=" * 60)

    # Step 1: Scrape Instagram posts
    logger.info("Step 1: Collecting Instagram fashion posts...")
    if use_sample_data:
        logger.info("Using sample data (live scraping disabled).")
        posts = get_sample_data()
    else:
        logger.info("Scraping live Instagram data...")
        posts = scrape_instagram_posts()

    if not posts:
        logger.error("No posts collected. Exiting.")
        sys.exit(1)

    logger.info("Collected %d posts.", len(posts))

    # Step 2: Calculate viral scores
    logger.info("Step 2: Calculating viral scores...")
    posts = calculate_viral_scores(posts)

    # Step 3: Select top posts
    logger.info("Step 3: Selecting top viral posts...")
    top_posts = select_top_posts(posts)
    logger.info("Selected %d top posts.", len(top_posts))

    # Step 4: Send data to Gemini for analysis
    logger.info("Step 4: Analyzing posts with Gemini 2.5...")
    analysis = send_data_to_gemini(top_posts)

    # Step 5: Generate report
    logger.info("Step 5: Generating WhatsApp report...")
    report = generate_report(top_posts, analysis)

    # Step 6: Print WhatsApp message output
    logger.info("Step 6: Printing WhatsApp message output...")
    print_whatsapp_message(report)

    logger.info("Pipeline completed successfully!")


def main() -> None:
    """Entry point with argument parsing."""
    parser = argparse.ArgumentParser(
        description="Instagram Viral Fashion Content Analyzer"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        default=False,
        help="Use sample data instead of live Instagram scraping",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        default=False,
        help="Enable debug logging",
    )

    args = parser.parse_args()

    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)

    run_pipeline(use_sample_data=args.sample)


if __name__ == "__main__":
    main()
