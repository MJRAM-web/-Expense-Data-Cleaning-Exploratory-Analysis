import csv
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scraper import parse_quotes, find_next_page, save_csv, scrape_pages

FIXTURE = Path(__file__).resolve().parents[1] / "sample_data" / "demo.html"

class FakeResponse:
    def __init__(self, text, url):
        self.text, self.url = text, url
    def raise_for_status(self):
        return None

class FakeSession:
    def __init__(self, pages):
        self.pages, self.requested = pages, []
    def get(self, url, headers, timeout):
        self.requested.append(url)
        return FakeResponse(self.pages[url], url)

class ScraperTests(unittest.TestCase):
    def setUp(self):
        self.html = FIXTURE.read_text(encoding="utf-8")

    def test_parse_three_quotes_and_fields(self):
        rows = parse_quotes(self.html, "https://example.test/")
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["author"], "Albert Einstein")
        self.assertEqual(rows[0]["tags"], "change|deep-thoughts")

    def test_incomplete_card_is_skipped(self):
        self.assertEqual(parse_quotes('<div class="quote"><span class="text">x</span></div>'), [])

    def test_relative_next_page_is_resolved(self):
        html = '<li class="next"><a href="/page/2/">Next</a></li>'
        self.assertEqual(find_next_page(html, "https://example.test/page/1/"), "https://example.test/page/2/")

    def test_missing_next_page_returns_none(self):
        self.assertIsNone(find_next_page("<html></html>", "https://example.test/"))

    def test_csv_writes_header_and_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sub" / "quotes.csv"
            self.assertEqual(save_csv(parse_quotes(self.html), path), 3)
            with path.open(encoding="utf-8-sig", newline="") as f:
                self.assertEqual(len(list(csv.DictReader(f))), 3)

    def test_two_page_scrape_uses_pagination(self):
        first = "https://example.test/"
        second = "https://example.test/page/2/"
        html1 = self.html.replace("</body>", '<li class="next"><a href="/page/2/">Next</a></li></body>')
        session = FakeSession({first: html1, second: self.html})
        rows = scrape_pages(first, max_pages=2, delay=0, session=session)
        self.assertEqual(len(rows), 6)
        self.assertEqual(session.requested, [first, second])

    def test_zero_pages_rejected(self):
        with self.assertRaises(ValueError):
            scrape_pages("https://example.test/", max_pages=0, session=FakeSession({}))

if __name__ == "__main__":
    unittest.main()
