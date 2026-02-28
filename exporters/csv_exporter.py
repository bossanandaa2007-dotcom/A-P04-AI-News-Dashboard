"""CSV export utilities for AI News Dashboard."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List


def export_to_csv(articles: List[Dict], csv_path: Path, logger) -> None:
    """Export article summaries to CSV format."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "source",
                "title",
                "link",
                "published",
                "summary_bullets",
                "why_it_matters",
            ],
        )
        writer.writeheader()

        for article in articles:
            bullets = article.get("summary_bullets", [])
            writer.writerow(
                {
                    "source": article.get("source", ""),
                    "title": article.get("title", ""),
                    "link": article.get("link", ""),
                    "published": article.get("published", ""),
                    "summary_bullets": " | ".join(bullets),
                    "why_it_matters": article.get("why_it_matters", ""),
                }
            )

    logger.info("CSV export successful: %s", csv_path)
