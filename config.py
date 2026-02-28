"""Project configuration for the AI News Dashboard."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = BASE_DIR / "outputs"
LOGS_DIR = BASE_DIR / "logs"

RSS_FEEDS = [
    {"name": "BBC World", "url": "https://feeds.bbci.co.uk/news/world/rss.xml"},
    {"name": "Reuters World", "url": "https://feeds.reuters.com/Reuters/worldNews"},
    {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml"},
]

TOP_N = 10
KEYWORDS = []
REQUEST_TIMEOUT = 10
PDF_TITLE = "AI News Dashboard Report"
GEMINI_MODEL = "gemini-1.5-flash"

CSV_OUTPUT_PATH = OUTPUTS_DIR / "news.csv"
PDF_OUTPUT_PATH = OUTPUTS_DIR / "news_report.pdf"
LOG_FILE_PATH = LOGS_DIR / "app.log"
