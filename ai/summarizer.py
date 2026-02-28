"""Summarization helpers using Gemini with fallback behavior."""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

import requests


def _first_two_sentences(text: str) -> str:
    """Return the first two sentences from text for fallback summary."""
    clean_text = re.sub(r"\s+", " ", (text or "").strip())
    if not clean_text:
        return "No description available."

    sentences = re.split(r"(?<=[.!?])\s+", clean_text)
    selected = [sentence.strip() for sentence in sentences if sentence.strip()][:2]
    if not selected:
        return clean_text

    return " ".join(selected)


def _fallback_summary(article: Dict) -> Tuple[List[str], str]:
    """Create fallback bullets and why-it-matters text from article description."""
    description = re.sub(r"\s+", " ", article.get("description", "").strip())
    title = article.get("title", "Untitled")
    split_sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", description) if part.strip()]

    if len(split_sentences) >= 2:
        bullets = [split_sentences[0], split_sentences[1]]
    elif len(split_sentences) == 1:
        bullets = [split_sentences[0], split_sentences[0]]
    else:
        fallback_text = _first_two_sentences(description)
        bullets = [fallback_text, fallback_text]

    why_it_matters = f"Why it matters: This update may impact readers following {title}."
    return bullets, why_it_matters


def _parse_ai_output(output_text: str, fallback: Tuple[List[str], str]) -> Tuple[List[str], str]:
    """Parse LLM output into exactly two bullets and one why-it-matters line."""
    fallback_bullets, fallback_why = fallback
    lines = [line.strip() for line in output_text.splitlines() if line.strip()]

    bullets: List[str] = []
    why_line = ""

    for line in lines:
        normalized = line.lstrip("-*0123456789. ").strip()
        lower_line = normalized.lower()

        if lower_line.startswith("why it matters"):
            why_line = normalized
        elif len(bullets) < 2:
            bullets.append(normalized)

    while len(bullets) < 2:
        bullets.append(fallback_bullets[len(bullets)])

    if not why_line:
        why_line = fallback_why

    if not why_line.lower().startswith("why it matters"):
        why_line = f"Why it matters: {why_line}"

    return bullets[:2], why_line


def _call_gemini(prompt: str, api_key: str, model: str, request_timeout: int) -> str:
    """Call Gemini generateContent API and return response text."""
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2},
    }

    response = requests.post(
        endpoint,
        params={"key": api_key},
        json=payload,
        timeout=request_timeout,
    )
    response.raise_for_status()
    data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        return ""

    parts = candidates[0].get("content", {}).get("parts", [])
    text_parts = [part.get("text", "") for part in parts if part.get("text")]
    return "\n".join(text_parts).strip()


def summarize_articles(
    articles: List[Dict], api_key: str, model: str, logger, request_timeout: int = 10
) -> List[Dict]:
    """Summarize articles with Gemini when key exists, otherwise use fallback."""
    if not articles:
        return articles

    if not api_key:
        logger.warning("GEMINI_API_KEY missing. Using fallback summarization for all articles.")
        for article in articles:
            bullets, why_it_matters = _fallback_summary(article)
            article["summary_bullets"] = bullets
            article["why_it_matters"] = why_it_matters
        return articles

    for article in articles:
        fallback = _fallback_summary(article)
        prompt = (
            "Summarize this news article for a beginner dashboard user.\n"
            "Return exactly:\n"
            "- Two concise bullet points\n"
            "- One line starting with 'Why it matters:'\n\n"
            f"Title: {article.get('title', '')}\n"
            f"Source: {article.get('source', '')}\n"
            f"Published: {article.get('published', '')}\n"
            f"Description: {article.get('description', '')}\n"
            f"Link: {article.get('link', '')}\n"
        )

        try:
            text = _call_gemini(
                prompt=prompt,
                api_key=api_key,
                model=model,
                request_timeout=request_timeout,
            )
            bullets, why_it_matters = _parse_ai_output(text, fallback)
            article["summary_bullets"] = bullets
            article["why_it_matters"] = why_it_matters
        except requests.RequestException as exc:
            logger.error("Gemini API request failed for '%s': %s", article.get("title"), exc)
            bullets, why_it_matters = fallback
            article["summary_bullets"] = bullets
            article["why_it_matters"] = why_it_matters
        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Gemini summarization failed for '%s': %s", article.get("title"), exc)
            bullets, why_it_matters = fallback
            article["summary_bullets"] = bullets
            article["why_it_matters"] = why_it_matters

    logger.info("Summarization finished for %s articles.", len(articles))
    return articles
