"""Content pipeline utilities — Hisham Ramadan.

Small, dependency-free helpers from the publishing workflow:
Arabic slug generation, reading-time estimation, and a static
sitemap builder for bilingual sites.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from xml.sax.saxutils import escape

_ARABIC_DIACRITICS = re.compile(r"[\u064b-\u0652\u0670]")


def slugify(title: str) -> str:
    """URL slug that keeps Arabic letters (readable Arabic URLs)."""
    text = unicodedata.normalize("NFKC", title).strip().lower()
    text = _ARABIC_DIACRITICS.sub("", text)
    text = re.sub(r"[^\w\u0600-\u06FF]+", "-", text, flags=re.UNICODE)
    return text.strip("-")


def reading_minutes(text: str, wpm: int = 180) -> int:
    """Reading time for Arabic prose (~180 words per minute)."""
    words = len(re.findall(r"\S+", text))
    return max(1, round(words / wpm))


@dataclass
class Page:
    path: str            # e.g. /ar/books/
    lastmod: date
    priority: float = 0.8
    changefreq: str = "weekly"


def build_sitemap(base_url: str, pages: list[Page]) -> str:
    """Render a sitemap.xml for a bilingual static site."""
    base = base_url.rstrip("/")
    rows = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for page in pages:
        rows += [
            "  <url>",
            f"    <loc>{escape(base + page.path)}</loc>",
            f"    <lastmod>{page.lastmod.isoformat()}</lastmod>",
            f"    <changefreq>{page.changefreq}</changefreq>",
            f"    <priority>{page.priority:.1f}</priority>",
            "  </url>",
        ]
    rows.append("</urlset>")
    return "\n".join(rows) + "\n"


def campaign_verdict(spend_egp: float, conversations: int) -> str:
    """Scale / watch / pause by cost per conversation."""
    if conversations == 0:
        return "watch"
    cpc = spend_egp / conversations
    if cpc < 16:
        return "scale"
    if cpc > 22:
        return "pause"
    return "watch"


if __name__ == "__main__":
    print(slugify("إزاي تبني متجر إلكتروني من الصفر؟"))
    print(reading_minutes("كلمة " * 900), "minutes")
    print(campaign_verdict(819.62, 215))
