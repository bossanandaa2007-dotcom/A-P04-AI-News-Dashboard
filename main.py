"""Entry point for the AI News Dashboard project."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from ai.summarizer import summarize_articles
from collectors.rss_collector import collect_articles
from config import (
    CSV_OUTPUT_PATH,
    GEMINI_MODEL,
    LOG_FILE_PATH,
    OUTPUTS_DIR,
    PDF_OUTPUT_PATH,
    PDF_TITLE,
    REQUEST_TIMEOUT,
    RSS_FEEDS,
    TOP_N,
    KEYWORDS,
)
from exporters.csv_exporter import export_to_csv
from exporters.pdf_exporter import export_to_pdf


def setup_logging(log_path: Path) -> logging.Logger:
    """Configure and return a logger for console and file output."""
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("ai_news_dashboard")
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def main() -> None:
    """Run the complete AI News Dashboard workflow."""
    load_dotenv()

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    logger = setup_logging(LOG_FILE_PATH)
    logger.info("Starting AI News Dashboard run.")

    articles = collect_articles(
        rss_feeds=RSS_FEEDS,
        top_n=TOP_N,
        keywords=KEYWORDS,
        timeout=REQUEST_TIMEOUT,
        logger=logger,
    )

    logger.info("Articles ready for summarization: %s", len(articles))

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", GEMINI_MODEL).strip() or GEMINI_MODEL

    articles = summarize_articles(
        articles=articles,
        api_key=api_key,
        model=model,
        logger=logger,
        request_timeout=REQUEST_TIMEOUT,
    )

    export_to_csv(articles=articles, csv_path=CSV_OUTPUT_PATH, logger=logger)
    export_to_pdf(articles=articles, pdf_path=PDF_OUTPUT_PATH, report_title=PDF_TITLE, logger=logger)

    logger.info("Run completed successfully.")
    print(f"Done. CSV: {CSV_OUTPUT_PATH}")
    print(f"Done. PDF: {PDF_OUTPUT_PATH}")


if __name__ == "__main__":
    main()
