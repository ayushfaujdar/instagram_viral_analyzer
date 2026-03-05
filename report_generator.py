"""
WhatsApp report generator module.
Formats the analysis results into a WhatsApp-style message report.
"""

import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def _format_number(num: int) -> str:
    """Format large numbers for readability (e.g., 125000 -> 125k)."""
    if num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.1f}k"
    else:
        return str(num)


def _generate_post_section(rank: int, post: dict, analysis: dict) -> str:
    """
    Generate the report section for a single post.

    Args:
        rank: The ranking number (1-5).
        post: Post data dictionary.
        analysis: Individual analysis for this post from Gemini.

    Returns:
        Formatted string for this post's section.
    """
    username = post.get("username", "unknown")
    likes = _format_number(post.get("likes", 0))
    comments = _format_number(post.get("comments", 0))
    views = _format_number(post.get("views", 0))
    viral_score = f"{post.get('viral_score', 0):,.0f}"
    media_type = post.get("media_type", "unknown").capitalize()

    caption_summary = analysis.get("caption_summary", "N/A")
    viral_reasons = analysis.get("why_it_went_viral", {})
    key_learning = analysis.get("key_learning", "N/A")

    hook_style = viral_reasons.get("hook_style", "N/A")
    visual_pattern = viral_reasons.get("visual_pattern", "N/A")
    hashtag_strategy = viral_reasons.get("hashtag_strategy", "N/A")
    audience_appeal = viral_reasons.get("audience_appeal", "N/A")

    section = f"""
━━━━━━━━━━━━━━━━━━━━━━━
*🔥 Top Viral Post {rank}*
━━━━━━━━━━━━━━━━━━━━━━━

*Account:* @{username}
*Type:* {media_type}
*Likes:* {likes}
*Comments:* {comments}
*Views:* {views}
*Viral Score:* {viral_score}

*📝 Caption Summary:*
{caption_summary}

*💡 Why It Went Viral:*
• *Hook Style:* {hook_style}
• *Visual Pattern:* {visual_pattern}
• *Hashtag Strategy:* {hashtag_strategy}
• *Audience Appeal:* {audience_appeal}

*🎯 Key Learning:*
{key_learning}
"""
    return section


def _generate_trends_section(trends: dict) -> str:
    """Generate the overall trends section."""
    trending_styles = trends.get("trending_styles", [])
    common_hooks = trends.get("common_hooks", [])
    visual_formats = trends.get("visual_formats", [])
    caption_patterns = trends.get("caption_patterns", [])

    styles_list = "\n".join(f"  • {s}" for s in trending_styles) if trending_styles else "  • No data"
    hooks_list = "\n".join(f"  • {h}" for h in common_hooks) if common_hooks else "  • No data"
    formats_list = "\n".join(f"  • {f}" for f in visual_formats) if visual_formats else "  • No data"
    patterns_list = "\n".join(f"  • {p}" for p in caption_patterns) if caption_patterns else "  • No data"

    section = f"""
━━━━━━━━━━━━━━━━━━━━━━━
*📊 Overall Fashion Trends This Week*
━━━━━━━━━━━━━━━━━━━━━━━

*Trending Styles:*
{styles_list}

*Common Hooks:*
{hooks_list}

*Visual Formats:*
{formats_list}

*Caption Patterns:*
{patterns_list}
"""
    return section


def _generate_strategy_section(strategy: dict) -> str:
    """Generate the content strategy suggestions section."""
    post_style = strategy.get("post_style_to_replicate", "N/A")
    hook_ideas = strategy.get("hook_ideas", [])
    caption_structure = strategy.get("caption_structure", "N/A")
    hashtag_strategy = strategy.get("hashtag_strategy", "N/A")

    hooks_list = "\n".join(f"  • {h}" for h in hook_ideas) if hook_ideas else "  • No data"

    section = f"""
━━━━━━━━━━━━━━━━━━━━━━━
*🚀 Content Strategy Suggestions*
━━━━━━━━━━━━━━━━━━━━━━━

*Post Style to Replicate:*
{post_style}

*Hook Ideas:*
{hooks_list}

*Caption Structure:*
{caption_structure}

*Hashtag Strategy:*
{hashtag_strategy}
"""
    return section


def generate_report(top_posts: list[dict], analysis: dict) -> str:
    """
    Generate the full WhatsApp-style report.

    Args:
        top_posts: List of top viral post data dictionaries.
        analysis: Dictionary containing Gemini's analysis.

    Returns:
        Formatted report string.
    """
    individual_analyses = analysis.get("individual_analyses", [])
    overall_trends = analysis.get("overall_trends", {})
    strategy = analysis.get("content_strategy_suggestions", {})

    report_date = datetime.now(timezone.utc).strftime("%B %d, %Y")

    # Header
    report = f"""
╔══════════════════════════════════════╗
║   *WEEKLY FASHION VIRAL REPORT*     ║
║   📅 {report_date}              ║
╚══════════════════════════════════════╝

*Powered by Gemini 2.5 AI Analysis*
_Analyzing the top viral fashion content on Instagram_
"""

    # Individual post sections
    for i, post in enumerate(top_posts):
        # Match analysis to post by index
        post_analysis = {}
        if i < len(individual_analyses):
            post_analysis = individual_analyses[i]

        report += _generate_post_section(i + 1, post, post_analysis)

    # Overall trends
    report += _generate_trends_section(overall_trends)

    # Strategy suggestions
    report += _generate_strategy_section(strategy)

    # Footer
    report += """
━━━━━━━━━━━━━━━━━━━━━━━
_This report was auto-generated by the_
_Instagram Viral Fashion Content Analyzer_
_using Google Gemini 2.5 AI_
━━━━━━━━━━━━━━━━━━━━━━━
"""

    logger.info("Report generated successfully.")
    return report


def print_whatsapp_message(report: str) -> None:
    """
    Print the report in WhatsApp simulation format.

    Args:
        report: The formatted report string.
    """
    whatsapp_output = f"""
{'=' * 50}
        📱 WHATSAPP MESSAGE OUTPUT
{'=' * 50}

[Weekly Viral Fashion Report]

{report}

{'=' * 50}
  📱 END OF WHATSAPP MESSAGE
{'=' * 50}

ℹ️  This output will later be connected to WhatsApp.
    The message above is formatted for WhatsApp delivery.
"""
    print(whatsapp_output)
