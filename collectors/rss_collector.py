"""RSS collection utilities for the AI News Dashboard."""

from __future__ import annotations

from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Dict, List

import feedparser
import requests


def _parse_published_datetime(entry: Dict) -> datetime:
    """Convert an RSS entry publication value to datetime for sorting."""
    published_text = entry.get("published") or entry.get("updated")
    if not published_text:
        return datetime.min

    try:
        return parsedate_to_datetime(published_text).replace(tzinfo=None)
    except (TypeError, ValueError, OverflowError):
        return datetime.min


def _matches_keywords(title: str, summary: str, keywords: List[str]) -> bool:
    """Return True when article matches at least one keyword.

    When keyword list is empty, every article is accepted.
    """
    if not keywords:
        return True

    haystack = f"{title} {summary}".lower()
    return any(keyword.lower() in haystack for keyword in keywords)


def _fetch_single_feed(feed_name: str, feed_url: str, timeout: int, logger) -> List[Dict]:
    """Fetch and parse one RSS feed and return normalized article dictionaries."""
    try:
        response = requests.get(feed_url, timeout=timeout)
        response.raise_for_status()
        parsed_feed = feedparser.parse(response.content)
    except requests.RequestException as exc:
        logger.error("Feed request failed for %s (%s): %s", feed_name, feed_url, exc)
        return []
    except Exception as exc:  # pylint: disable=broad-except
        logger.error("Unexpected feed parsing error for %s: %s", feed_name, exc)
        return []

    articles = []
    for entry in parsed_feed.entries:
        title = (entry.get("title") or "Untitled").strip()
        link = (entry.get("link") or "").strip()
        published = (entry.get("published") or entry.get("updated") or "Unknown date").strip()
        summary = (entry.get("summary") or entry.get("description") or "").strip()
        source = feed_name

        articles.append(
            {
                "source": source,
                "title": title,
                "link": link,
                "published": published,
                "description": summary,
                "_published_dt": _parse_published_datetime(entry),
            }
        )

    return articles


def collect_articles(rss_feeds: List[Dict], top_n: int, keywords: List[str], timeout: int, logger) -> List[Dict]:
    """Collect, filter, sort, and trim RSS articles from configured feeds."""
    all_articles: List[Dict] = []

    for feed in rss_feeds:
        feed_name = feed.get("name", "Unknown Source")
        feed_url = feed.get("url", "")
        if not feed_url:
            logger.warning("Skipping feed with missing URL: %s", feed_name)
            continue

        articles = _fetch_single_feed(feed_name, feed_url, timeout, logger)
        all_articles.extend(articles)

    filtered_articles = [
        article
        for article in all_articles
        if _matches_keywords(article["title"], article["description"], keywords)
    ]

    filtered_articles.sort(key=lambda item: item["_published_dt"], reverse=True)
    final_articles = filtered_articles[:top_n]

    for article in final_articles:
        article.pop("_published_dt", None)

    logger.info(
        "Fetched %s raw articles, %s after filtering, returning top %s.",
        len(all_articles),
        len(filtered_articles),
        len(final_articles),
    )

    return final_articles
