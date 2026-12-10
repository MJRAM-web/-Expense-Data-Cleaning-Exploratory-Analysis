from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

import bleach
import mistune

ALLOWED_TAGS = set(bleach.sanitizer.ALLOWED_TAGS) | {
    "h1", "h2", "h3", "h4", "h5", "h6", "p", "pre", "code",
    "blockquote", "ul", "ol", "li", "hr", "br", "table",
    "thead", "tbody", "tr", "th", "td", "del", "img",
}
ALLOWED_ATTRIBUTES = {
    "a": ["href", "title"],
    "img": ["src", "alt", "title"],
    "code": ["class"],
    "pre": ["class"],
    "th": ["align"],
    "td": ["align"],
}
ALLOWED_PROTOCOLS = {"http", "https", "mailto"}


def create_markdown_parser():
    return mistune.create_markdown(
        renderer=mistune.HTMLRenderer(escape=True),
        plugins=["table", "strikethrough"],
    )


def render_markdown(markdown_text: str) -> str:
    """Convert Markdown to sanitized HTML body content."""
    rendered = create_markdown_parser()(markdown_text)
    return bleach.clean(
        rendered,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True,
        strip_comments=True,
    )


def build_html_document(markdown_text: str, title: str = "Markdown Document") -> str:
    """Wrap rendered Markdown in a complete responsive HTML document."""
    safe_title = html.escape(title, quote=True)
    body = render_markdown(markdown_text)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{safe_title}</title>
  <style>
    body {{ max-width: 900px; margin: 40px auto; padding: 0 22px;
      font-family: system-ui, -apple-system, Segoe UI, sans-serif;
      line-height: 1.7; color: #243044; background: #f7f9fc; }}
    main {{ background: white; padding: 32px 38px; border-radius: 14px;
      box-shadow: 0 8px 30px rgba(25, 40, 65, .08); }}
    h1, h2, h3 {{ line-height: 1.25; color: #14213d; }}
    h1 {{ border-bottom: 2px solid #e7edf5; padding-bottom: 12px; }}
    a {{ color: #1459a6; }}
    pre {{ overflow-x: auto; padding: 16px; background: #f0f3f8; border-radius: 8px; }}
    code {{ font-family: Consolas, Monaco, monospace; }}
    :not(pre) > code {{ background: #edf1f7; padding: 2px 5px; border-radius: 4px; }}
    blockquote {{ border-left: 4px solid #89a8d0; padding-left: 16px; color: #52627a; }}
    table {{ width: 100%; border-collapse: collapse; display: block; overflow-x: auto; }}
    th, td {{ border: 1px solid #dce3ec; padding: 9px 12px; text-align: left; }}
    th {{ background: #f0f4f9; }}
    img {{ max-width: 100%; height: auto; }}
  </style>
</head>
<body>
  <main>
{body}
  </main>
</body>
</html>
"""


def convert_file(input_path: str | Path, output_path: str | Path, title: str | None = None) -> dict:
    """Convert one Markdown file into HTML and return conversion metadata."""
    source = Path(input_path)
    destination = Path(output_path)

    if not source.exists() or not source.is_file():
        raise FileNotFoundError(f"Input Markdown file not found: {source}")
    if source.suffix.lower() not in {".md", ".markdown"}:
        raise ValueError("Input file must have a .md or .markdown extension.")

    markdown_text = source.read_text(encoding="utf-8")
    document_title = title or source.stem.replace("-", " ").replace("_", " ").title()
    html_document = build_html_document(markdown_text, document_title)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html_document, encoding="utf-8")

    return {
        "input_file": str(source),
        "output_file": str(destination),
        "title": document_title,
        "characters_read": len(markdown_text),
        "headings_found": len(re.findall(r"(?m)^#{1,6}\\s+", markdown_text)),
        "markdown_links_found": len(re.findall(r"\\[[^\\]]+\\]\\([^)]+\\)", markdown_text)),
        "output_bytes": destination.stat().st_size,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert Markdown (.md) documents into styled, sanitized HTML."
    )
    parser.add_argument("input", help="Path to the source .md file.")
    parser.add_argument("-o", "--output", help="HTML output path; defaults to the same basename.")
    parser.add_argument("--title", help="Optional HTML page title.")
    parser.add_argument("--report", help="Optional JSON conversion report path.")
    args = parser.parse_args()

    try:
        source = Path(args.input)
        destination = Path(args.output) if args.output else source.with_suffix(".html")
        result = convert_file(source, destination, args.title)
        print("Markdown to HTML conversion successful.")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if args.report:
            report_path = Path(args.report)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Report saved to: {report_path.resolve()}")
        return 0
    except (OSError, ValueError) as error:
        print(f"Conversion error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
