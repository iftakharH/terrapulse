#!/usr/bin/env python3
"""Point URL-dependent metadata at the deployed site.

Run once the production URL is known, e.g.:

    python scripts/set_site_url.py --url https://terrapulse.pages.dev

Updates:
  - index.html: og:image, twitter:image, og:url, <link rel=canonical>
  - robots.txt: Sitemap line
  - sitemap.xml: written with the site URL

Idempotent: safe to re-run with the same or a different URL.
"""
import argparse
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="Production URL, e.g. https://terrapulse.pages.dev")
    args = ap.parse_args()

    base = args.url.strip().rstrip("/") + "/"
    if not re.match(r"^https?://", base):
        raise SystemExit("URL must start with http:// or https://")

    # index.html -------------------------------------------------------------
    html = (ROOT / "index.html").read_text(encoding="utf-8")

    html = re.sub(
        r'(<meta (?:property|name)="(?:og:image|twitter:image)" content=")[^"]*(")',
        rf"\g<1>{base}assets/og.jpg\g<2>",
        html,
    )

    if '<meta property="og:url"' in html:
        html = re.sub(
            r'(<meta property="og:url" content=")[^"]*(")',
            rf"\g<1>{base}\g<2>",
            html,
        )
    else:
        html = html.replace(
            '<meta property="og:type" content="website" />',
            f'<meta property="og:type" content="website" />\n<meta property="og:url" content="{base}" />',
            1,
        )

    if '<link rel="canonical"' in html:
        html = re.sub(
            r'(<link rel="canonical" href=")[^"]*(")',
            rf"\g<1>{base}\g<2>",
            html,
        )
    else:
        html = html.replace(
            '<link rel="manifest" href="./site.webmanifest" />',
            f'<link rel="canonical" href="{base}" />\n<link rel="manifest" href="./site.webmanifest" />',
            1,
        )

    (ROOT / "index.html").write_text(html, encoding="utf-8")

    # robots.txt -------------------------------------------------------------
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    robots = robots.replace("# Add a Sitemap: line once the production domain is known.\n", "")
    robots = re.sub(r"(?m)^Sitemap:.*\n?", "", robots).rstrip() + f"\n\nSitemap: {base}sitemap.xml\n"
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")

    # sitemap.xml ------------------------------------------------------------
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{escape(base)}</loc>\n"
        "    <changefreq>monthly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    print(f"site URL set to {base}")
    print("updated index.html, robots.txt, sitemap.xml")


if __name__ == "__main__":
    main()
