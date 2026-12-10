# Web Scraper (BeautifulSoup) – CODTECH Python Programming Internship

## Project overview
This beginner-to-intermediate project extracts quote text, author names and tags from public HTML pages using Python, Requests and BeautifulSoup. It follows the site's Next pagination link up to a user-defined page limit and saves records to CSV.

The supplied CODTECH internship PDF lists the project title as **WEB SCRAPER (BEAUTIFULSOUP)**. It states that the title is provided and the development approach is up to the intern; basic, intermediate or advanced implementations are acceptable. This project uses a beginner-to-intermediate approach.

## Files
- `scraper.py` — HTML parser, pagination, HTTP requests, command-line options and CSV export.
- `requirements.txt` — Python dependencies.
- `sample_data/demo.html` — hand-created HTML fixture for offline demonstration.
- `outputs/demo_quotes.csv` — generated example CSV.
- `outputs/demo_run.txt` — captured demonstration output.
- `tests/test_scraper.py` — normal and boundary tests, including mocked pagination.
- `tests/test_results.txt` — recorded test results.

## Setup
Python 3.9+ is recommended.

```bash
python -m pip install -r requirements.txt
```

## Offline demonstration (no internet required)
```bash
python scraper.py --input-html sample_data/demo.html --output outputs/demo_quotes.csv
```
The output is based on the local synthetic fixture, not a claim of a live scrape.

## Scrape the public practice site
The default target is `https://quotes.toscrape.com/`:

```bash
python scraper.py --url https://quotes.toscrape.com/ --pages 2 --delay 1 --output outputs/quotes.csv
```
Options: `--url`, `--pages`, `--delay`, `--timeout`, `--output`, and `--input-html`.

Before scraping any site, review its terms, robots.txt and access rules. Use only pages you are permitted to access, keep request rates low, and do not attempt to bypass logins, CAPTCHAs, paywalls or other access controls.

## CSV columns
- `quote`: visible quote text.
- `author`: author label.
- `tags`: tags joined by `|`.
- `source_page`: URL or fixture identifier.

## Tests
```bash
python -m unittest discover -s tests -v
```
Tests use local HTML and a fake session; they do not access the network.

## Observations
- CSS selectors identify quote cards, text, author labels, tags and pagination links.
- `urljoin` converts relative next-page links into absolute URLs.
- Incomplete cards are skipped instead of producing blank quote/author rows.
- CSV output can be opened in spreadsheet software.

## Limitations
- Selectors are designed for the Quotes to Scrape practice site's HTML and may need adjustment for other sites.
- Requests and BeautifulSoup do not run JavaScript; client-rendered content may not be present in server HTML.
- The scraper does not access private pages or bypass access controls.
- Live output depends on the practice site being reachable when the command is run.
