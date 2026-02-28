"""PDF export utilities for AI News Dashboard."""

from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path
from typing import Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer


def _build_styles():
    """Create reusable paragraph styles for a clean report layout."""
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#0b3d91"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        textColor=colors.HexColor("#4b5563"),
        spaceAfter=14,
    )
    article_title_style = ParagraphStyle(
        "ArticleTitle",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#111827"),
        spaceAfter=6,
    )
    meta_style = ParagraphStyle(
        "Meta",
        parent=styles["BodyText"],
        fontSize=9.5,
        textColor=colors.HexColor("#4b5563"),
        leading=13,
        spaceAfter=5,
    )
    link_style = ParagraphStyle(
        "Link",
        parent=styles["BodyText"],
        fontSize=9.5,
        textColor=colors.HexColor("#1d4ed8"),
        leading=13,
        spaceAfter=7,
    )
    bullet_style = ParagraphStyle(
        "Bullet",
        parent=styles["BodyText"],
        fontSize=10.5,
        leading=15,
        leftIndent=16,
        firstLineIndent=-10,
        spaceAfter=4,
    )
    why_style = ParagraphStyle(
        "Why",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor("#7c2d12"),
        backColor=colors.HexColor("#fff7ed"),
        borderPadding=6,
        spaceAfter=12,
    )

    return {
        "title": title_style,
        "subtitle": subtitle_style,
        "article_title": article_title_style,
        "meta": meta_style,
        "link": link_style,
        "bullet": bullet_style,
        "why": why_style,
    }


def export_to_pdf(articles: List[Dict], pdf_path: Path, report_title: str, logger) -> None:
    """Export article summaries to a polished PDF report."""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title=report_title,
        author="AI News Dashboard",
    )

    s = _build_styles()
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    story = [
        Paragraph(escape(report_title), s["title"]),
        Paragraph(f"Generated on {generated_at}", s["subtitle"]),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#d1d5db"), spaceAfter=12),
    ]

    if not articles:
        story.append(Paragraph("No articles available for this run.", s["meta"]))
    else:
        for index, article in enumerate(articles, start=1):
            title = escape(article.get("title", "Untitled"))
            source = escape(article.get("source", "Unknown"))
            published = escape(article.get("published", "Unknown date"))
            link = escape(article.get("link", ""))

            story.append(Paragraph(f"{index}. {title}", s["article_title"]))
            story.append(Paragraph(f"<b>Source:</b> {source} &nbsp;&nbsp; <b>Date:</b> {published}", s["meta"]))

            if link:
                story.append(Paragraph(f'<b>Link:</b> <link href="{link}" color="blue">{link}</link>', s["link"]))
            else:
                story.append(Paragraph("<b>Link:</b> Not available", s["meta"]))

            bullets = article.get("summary_bullets", []) or ["Summary not available.", "No additional context."]
            for bullet in bullets[:2]:
                story.append(Paragraph(f"• {escape(str(bullet))}", s["bullet"]))

            why_text = article.get("why_it_matters", "Why it matters: Not available.")
            story.append(Paragraph(escape(str(why_text)), s["why"]))
            story.append(
                HRFlowable(
                    width="100%",
                    thickness=0.7,
                    color=colors.HexColor("#e5e7eb"),
                    spaceBefore=2,
                    spaceAfter=10,
                )
            )

    document.build(story)
    logger.info("PDF export successful: %s", pdf_path)
