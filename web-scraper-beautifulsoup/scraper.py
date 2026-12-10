from __future__ import annotations
import argparse
import csv
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

USER_AGENT = "CODTECH-BeautifulSoup-EducationalScraper/1.0"
FIELDS = ["quote", "author", "tags", "source_page"]


def parse_quotes(html: str, page_url: str = "") -> list[dict[str, str]]:
    """Extract quote text, author, tags and source page from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for card in soup.select("div.quote"):
        quote = card.select_one("span.text")
        author = card.select_one("small.author")
        if quote is None or author is None:
            continue
        tags = [tag.get_text(" ", strip=True) for tag in card.select("div.tags a.tag")]
        rows.append({
            "quote": quote.get_text(" ", strip=True),
            "author": author.get_text(" ", strip=True),
            "tags": "|".join(tags),
            "source_page": page_url,
        })
    return rows


def find_next_page(html: str, current_url: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    link = soup.select_one("li.next a")
    href = link.get("href") if link else None
    return urljoin(current_url, href) if href else None


def scrape_pages(start_url: str, max_pages: int = 2, delay: float = 1.0,
                 timeout: float = 15.0, session: requests.Session | None = None):
    if max_pages < 1:
        raise ValueError("max_pages must be at least 1")
    if delay < 0 or timeout <= 0:
        raise ValueError("delay must be non-negative and timeout must be positive")
    owns_session = session is None
    client = session or requests.Session()
    rows, url = [], start_url
    try:
        for page_index in range(max_pages):
            if not url:
                break
            response = client.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
            response.raise_for_status()
            page_url = getattr(response, "url", None) or url
            rows.extend(parse_quotes(response.text, page_url))
            url = find_next_page(response.text, page_url)
            if url and page_index < max_pages - 1 and delay:
                time.sleep(delay)
    finally:
        if owns_session:
            client.close()
    return rows


def save_csv(rows, output_path: str | Path) -> int:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in FIELDS})
            count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Scrape public quote pages using BeautifulSoup.")
    parser.add_argument("--url", default="https://quotes.toscrape.com/", help="Starting public page URL")
    parser.add_argument("--pages", type=int, default=2, help="Maximum pages to scrape")
    parser.add_argument("--delay", type=float, default=1.0, help="Delay between page requests")
    parser.add_argument("--timeout", type=float, default=15.0, help="HTTP timeout in seconds")
    parser.add_argument("--output", default="outputs/quotes.csv", help="CSV output path")
    parser.add_argument("--input-html", help="Local HTML fixture; use this for offline demo")
    args = parser.parse_args()
    try:
        if args.input_html:
            fixture = Path(args.input_html)
            if not fixture.is_file():
                raise FileNotFoundError(f"HTML fixture not found: {fixture}")
            rows = parse_quotes(fixture.read_text(encoding="utf-8"), "local://sample_data/demo.html")
            mode = "offline HTML fixture"
        else:
            rows = scrape_pages(args.url, args.pages, args.delay, args.timeout)
            mode = f"web pages from {args.url}"
        count = save_csv(rows, args.output)
        print(f"Mode: {mode}\nRecords extracted: {count}\nCSV saved to: {Path(args.output).resolve()}")
        return 0
    except (OSError, requests.RequestException, ValueError) as exc:
        print(f"Scraper error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
