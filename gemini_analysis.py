"""
Gemini 2.5 analysis module.
Sends viral post data to Google Gemini for AI-powered analysis.
"""

import json
import logging
import re

from google import genai
from google.genai import types

import config

logger = logging.getLogger(__name__)


def create_gemini_client() -> genai.Client:
    """Create and return a Gemini API client."""
    if not config.GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is not set. Please set the environment variable "
            "or update config.py."
        )
    client = genai.Client(api_key=config.GEMINI_API_KEY)
    logger.info("Gemini API client created successfully.")
    return client


def build_analysis_prompt(posts: list[dict]) -> str:
    """
    Build the analysis prompt for Gemini.

    Args:
        posts: List of top viral post data dictionaries.

    Returns:
        A formatted prompt string.
    """
    posts_summary = []
    for i, post in enumerate(posts, 1):
        post_text = (
            f"Post {i}:\n"
            f"  Account: @{post.get('username', 'unknown')}\n"
            f"  URL: {post.get('url', 'N/A')}\n"
            f"  Media Type: {post.get('media_type', 'unknown')}\n"
            f"  Likes: {post.get('likes', 0):,}\n"
            f"  Comments: {post.get('comments', 0):,}\n"
            f"  Views: {post.get('views', 0):,}\n"
            f"  Viral Score: {post.get('viral_score', 0):,.0f}\n"
            f"  Caption: {post.get('caption', 'No caption')}\n"
            f"  Hashtags: {', '.join(post.get('hashtags', []))}\n"
            f"  Posted: {post.get('posting_time', 'Unknown')}\n"
        )
        posts_summary.append(post_text)

    posts_block = "\n".join(posts_summary)

    prompt = f"""You are a social media analyst specializing in Instagram fashion content.

Analyze these top 5 viral Instagram fashion posts from the past week and provide detailed insights.

{posts_block}

Please provide your analysis in the following JSON structure:

{{
    "individual_analyses": [
        {{
            "post_number": 1,
            "account": "@username",
            "caption_summary": "Brief summary of the caption",
            "why_it_went_viral": {{
                "hook_style": "Description of the hook strategy used",
                "visual_pattern": "Description of visual elements that drove engagement",
                "hashtag_strategy": "Analysis of hashtag usage",
                "audience_appeal": "Why this resonated with the audience"
            }},
            "key_learning": "Main takeaway from this post's success"
        }}
    ],
    "overall_trends": {{
        "trending_styles": ["list of trending fashion styles this week"],
        "common_hooks": ["list of common hook strategies"],
        "visual_formats": ["list of visual format trends"],
        "caption_patterns": ["list of caption writing patterns"]
    }},
    "content_strategy_suggestions": {{
        "post_style_to_replicate": "Recommended post style",
        "hook_ideas": ["list of hook ideas to try"],
        "caption_structure": "Recommended caption structure",
        "hashtag_strategy": "Recommended hashtag approach"
    }}
}}

Be specific, actionable, and insightful. Base your analysis on the actual data provided.
Keep each string value concise (under 200 characters).
Return ONLY valid JSON. No markdown, no code blocks, no extra text."""

    return prompt


def _extract_json_from_text(text: str) -> dict:
    """
    Extract and parse JSON from a text response, handling markdown code blocks
    and other formatting issues.

    Args:
        text: Raw text that may contain JSON.

    Returns:
        Parsed dictionary.

    Raises:
        json.JSONDecodeError: If no valid JSON can be extracted.
    """
    cleaned = text.strip()

    # Try direct parsing first
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Remove markdown code blocks
    code_block_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?\s*```", cleaned, re.DOTALL)
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Try to find JSON object in the text
    brace_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    raise json.JSONDecodeError("Could not extract valid JSON from response", cleaned, 0)


def send_data_to_gemini(posts: list[dict]) -> dict:
    """
    Send top viral posts to Gemini for analysis.

    Args:
        posts: List of top viral post data dictionaries.

    Returns:
        Dictionary containing Gemini's analysis.
    """
    client = create_gemini_client()

    prompt = build_analysis_prompt(posts)
    logger.info("Sending %d posts to Gemini for analysis...", len(posts))

    response_text = ""
    try:
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=8192,
            ),
        )

        response_text = response.text.strip()
        analysis = _extract_json_from_text(response_text)
        logger.info("Gemini analysis received successfully.")
        return analysis

    except json.JSONDecodeError as e:
        logger.error("Failed to parse Gemini response as JSON: %s", e)
        logger.debug("Raw response: %s", response_text)
        return _get_fallback_analysis(posts)

    except Exception as e:
        logger.error("Error communicating with Gemini: %s", e)
        return _get_fallback_analysis(posts)


def _get_fallback_analysis(posts: list[dict]) -> dict:
    """
    Generate a fallback analysis when Gemini is unavailable.

    Args:
        posts: List of post data dictionaries.

    Returns:
        A basic analysis dictionary.
    """
    logger.warning("Using fallback analysis (Gemini unavailable).")

    individual = []
    for i, post in enumerate(posts, 1):
        individual.append({
            "post_number": i,
            "account": f"@{post.get('username', 'unknown')}",
            "caption_summary": (post.get("caption", "")[:100] + "..."
                                if len(post.get("caption", "")) > 100
                                else post.get("caption", "")),
            "why_it_went_viral": {
                "hook_style": "Analysis unavailable - Gemini API error",
                "visual_pattern": "Analysis unavailable - Gemini API error",
                "hashtag_strategy": f"Used {len(post.get('hashtags', []))} hashtags",
                "audience_appeal": "Analysis unavailable - Gemini API error",
            },
            "key_learning": "Re-run with valid Gemini API key for full analysis.",
        })

    return {
        "individual_analyses": individual,
        "overall_trends": {
            "trending_styles": ["Analysis unavailable"],
            "common_hooks": ["Analysis unavailable"],
            "visual_formats": ["Analysis unavailable"],
            "caption_patterns": ["Analysis unavailable"],
        },
        "content_strategy_suggestions": {
            "post_style_to_replicate": "Analysis unavailable",
            "hook_ideas": ["Analysis unavailable"],
            "caption_structure": "Analysis unavailable",
            "hashtag_strategy": "Analysis unavailable",
        },
    }
