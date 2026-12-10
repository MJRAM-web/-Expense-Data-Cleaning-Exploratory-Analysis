# Markdown to HTML Converter – CODTECH Python Programming Internship

## Project overview
A Python command-line tool that converts Markdown (.md or .markdown) files into complete, responsive HTML documents. It uses Mistune to parse Markdown and Bleach to sanitize generated HTML before inserting it into the output document.

## Features
- Convert Markdown files into standalone HTML pages.
- Support headings, paragraphs, lists, links, bold, italic, inline code, fenced code blocks, tables, blockquotes and strikethrough.
- Add responsive CSS styling.
- Sanitize generated HTML with an explicit allowlist of tags, attributes and URL protocols.
- Create output directories automatically.
- Generate an optional JSON conversion report.
- Validate input file existence and extension.

## Folder structure
- converter.py — conversion logic and command-line interface.
- requirements.txt — package dependencies.
- sample_data/sample.md — sample Markdown input.
- outputs/sample.html — generated HTML output.
- outputs/conversion_report.json — sample conversion metadata.
- tests/test_converter.py — normal and boundary tests.
- tests/test_results.txt — recorded unit-test results.

## Requirements
- Python 3.9+
- Mistune 3.x
- Bleach

## Installation
From this project folder:

    python -m pip install -r requirements.txt

## Run the sample

    python converter.py sample_data/sample.md -o outputs/sample.html --title "CODTECH Markdown Converter Sample" --report outputs/conversion_report.json

Open outputs/sample.html in a browser to view the converted document.

## Convert your own Markdown file

    python converter.py my_notes.md -o website/my_notes.html --title "My Notes"

If -o is omitted, the tool creates an HTML file with the same base name as the Markdown input.

## Run tests

    python -m unittest discover -s tests -v

## How it works
1. Read the Markdown file using UTF-8 encoding.
2. Parse Markdown syntax with Mistune.
3. Sanitize rendered body HTML using Bleach.
4. Escape the page title and insert the sanitized body into a responsive HTML template.
5. Save the HTML document and optionally save conversion metadata as JSON.

## Observations
- A Markdown source can be rendered into a portable HTML document.
- Tables, fenced code blocks and common inline formatting are preserved.
- Sanitization helps prevent unsafe tags, attributes and URL schemes from being passed through.
- Conversion metadata makes the operation easier to inspect.

## Limitations
- The converter focuses on common Markdown syntax and does not implement every Markdown extension.
- Remote images and external links still require network access in a browser.
- Bleach uses an allowlist; unsupported tags or attributes may be removed.
- Advanced styling changes require editing the embedded CSS template.
