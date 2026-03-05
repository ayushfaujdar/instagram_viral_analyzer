# Instagram Viral Fashion Content Analyzer

A Python automation system that analyzes weekly viral Instagram posts in the Fashion category, explains why they went viral using Google Gemini 2.5, and generates a structured WhatsApp-style report.

## Features

- **Instagram Data Scraper**: Scrapes fashion posts from popular hashtags (#fashion, #streetstyle, #outfitinspo, #fashionreels, #fashionblogger)
- **Viral Scoring Engine**: Scores posts using the formula: `viral_score = likes + (comments * 3) + (views * 0.1)`
- **AI-Powered Analysis**: Uses Google Gemini 2.5 to analyze why posts went viral
- **WhatsApp Report Generator**: Outputs a formatted report ready for WhatsApp integration

## Project Structure

```
instagram_viral_analyzer/
├── main.py              # Main pipeline orchestrator
├── scraper.py           # Instagram data scraper using Instaloader
├── viral_scoring.py     # Viral score calculation and ranking
├── gemini_analysis.py   # Gemini 2.5 AI analysis integration
├── report_generator.py  # WhatsApp-style report formatter
├── config.py            # Configuration and environment variables
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment variables
└── README.md            # This file
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

Copy the example env file and fill in your values:

```bash
cp .env.example .env
```

Required:
- `GEMINI_API_KEY`: Your Google Gemini API key

Optional (for authenticated Instagram scraping):
- `INSTAGRAM_USERNAME`: Your Instagram username
- `INSTAGRAM_PASSWORD`: Your Instagram password

### 3. Export Environment Variables

```bash
export GEMINI_API_KEY=your_api_key_here
# Optional:
export INSTAGRAM_USERNAME=your_username
export INSTAGRAM_PASSWORD=your_password
```

## Usage

### Run with Sample Data (Recommended for First Run)

```bash
python main.py --sample
```

This uses built-in sample data to demonstrate the full pipeline without needing Instagram access.

### Run with Live Instagram Scraping

```bash
python main.py
```

### Enable Debug Logging

```bash
python main.py --sample --debug
```

## Pipeline Flow

1. **`scrape_instagram_posts()`** - Scrapes recent posts from fashion hashtags (or loads sample data)
2. **`calculate_viral_scores()`** - Calculates viral score for each post
3. **`select_top_posts()`** - Selects the top 5 posts by viral score
4. **`send_data_to_gemini()`** - Sends top posts to Gemini 2.5 for AI analysis
5. **`generate_report()`** - Formats the analysis into a WhatsApp-style report
6. **`print_whatsapp_message()`** - Prints the final formatted output

## Example Output

```
==================================================
        📱 WHATSAPP MESSAGE OUTPUT
==================================================

[Weekly Viral Fashion Report]

╔══════════════════════════════════════╗
║   *WEEKLY FASHION VIRAL REPORT*     ║
║   📅 March 05, 2026                ║
╚══════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━
*🔥 Top Viral Post 1*
━━━━━━━━━━━━━━━━━━━━━━━

*Account:* @thrift_queen
*Likes:* 210.0k
*Comments:* 8.9k
*Views:* 3.5M
*Viral Score:* 586,700

*💡 Why It Went Viral:*
• Strong hook with transformation content
• High contrast before/after visuals
• Trending sustainable fashion angle

*🎯 Key Learning:*
Transformation content with a sustainability angle
drives massive engagement in fashion.
...
```

## Configuration

Edit `config.py` to customize:

| Setting | Default | Description |
|---------|---------|-------------|
| `FASHION_HASHTAGS` | 5 hashtags | Hashtags to scrape |
| `POSTS_PER_HASHTAG` | 30 | Posts to fetch per hashtag |
| `DAYS_LOOKBACK` | 7 | Only posts from last N days |
| `TOP_N_POSTS` | 5 | Number of top posts in report |
| `REQUEST_DELAY_SECONDS` | 2 | Delay between API requests |

## Notes

- The WhatsApp output is **text-only simulation** — no real messages are sent
- Instagram scraping may be rate-limited; use authenticated mode for better results
- The Gemini analysis quality depends on the data quality provided
- Sample data mode is useful for testing without Instagram access
