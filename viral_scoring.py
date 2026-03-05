"""
Viral scoring module.
Calculates viral scores for Instagram posts and selects top performers.
"""

import logging

import config

logger = logging.getLogger(__name__)


def calculate_viral_score(post: dict) -> float:
    """
    Calculate the viral score for a single post.

    Formula: viral_score = likes + (comments * 3) + (views * 0.1)

    Args:
        post: Dictionary containing post data with 'likes', 'comments', 'views'.

    Returns:
        The calculated viral score.
    """
    likes = post.get("likes", 0)
    comments = post.get("comments", 0)
    views = post.get("views", 0)

    score = likes + (comments * 3) + (views * 0.1)
    return score


def calculate_viral_scores(posts: list[dict]) -> list[dict]:
    """
    Calculate viral scores for all posts and add the score to each post dict.

    Args:
        posts: List of post data dictionaries.

    Returns:
        The same list with 'viral_score' added to each post.
    """
    for post in posts:
        post["viral_score"] = calculate_viral_score(post)

    logger.info("Calculated viral scores for %d posts", len(posts))
    return posts


def select_top_posts(
    posts: list[dict],
    top_n: int = None,
) -> list[dict]:
    """
    Sort posts by viral score and select the top N.

    Args:
        posts: List of post data dictionaries with 'viral_score' field.
        top_n: Number of top posts to select. Defaults to config.TOP_N_POSTS.

    Returns:
        List of top N posts sorted by viral score (descending).
    """
    if top_n is None:
        top_n = config.TOP_N_POSTS

    sorted_posts = sorted(posts, key=lambda p: p.get("viral_score", 0), reverse=True)
    top_posts = sorted_posts[:top_n]

    logger.info("Selected top %d posts from %d total", len(top_posts), len(posts))

    for i, post in enumerate(top_posts, 1):
        logger.debug(
            "  #%d: @%s - Score: %.0f (Likes: %d, Comments: %d, Views: %d)",
            i,
            post.get("username", "unknown"),
            post.get("viral_score", 0),
            post.get("likes", 0),
            post.get("comments", 0),
            post.get("views", 0),
        )

    return top_posts
