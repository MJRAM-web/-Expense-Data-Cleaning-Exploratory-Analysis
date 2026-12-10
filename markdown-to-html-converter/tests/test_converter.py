import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from converter import build_html_document, render_markdown, convert_file


class MarkdownConverterTests(unittest.TestCase):
    def test_heading_and_bold_are_converted(self):
        output = render_markdown("# Heading\n\nA **bold** word.")
        self.assertIn("<h1>Heading</h1>", output)
        self.assertIn("<strong>bold</strong>", output)

    def test_table_is_converted(self):
        output = render_markdown("| A | B |\n|---|---|\n| 1 | 2 |")
        self.assertIn("<table>", output)
        self.assertIn("<td>1</td>", output)

    def test_fenced_code_is_preserved(self):
        output = render_markdown("```python\nprint('hello')\n```")
        self.assertIn("<pre>", output)
        self.assertIn("print", output)

    def test_raw_script_is_escaped(self):
        output = render_markdown("<script>alert('x')</script>")
        self.assertNotIn("<script>", output)
        self.assertIn("&lt;script&gt;", output)

    def test_unsafe_javascript_link_is_sanitized(self):
        output = render_markdown("[click](javascript:alert(1))")
        self.assertNotIn("javascript:", output)

    def test_complete_html_contains_title_and_viewport(self):
        output = build_html_document("# Hello", "Test Page")
        self.assertIn("<!doctype html>", output.lower())
        self.assertIn("<title>Test Page</title>", output)
        self.assertIn('name="viewport"', output)

    def test_convert_file_creates_output_and_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "input.md"
            target = Path(temp) / "nested" / "output.html"
            source.write_text("# Test\n\n[Python](https://python.org)", encoding="utf-8")
            result = convert_file(source, target)
            self.assertTrue(target.exists())
            self.assertEqual(result["headings_found"], 1)
            self.assertEqual(result["markdown_links_found"], 1)

    def test_missing_input_raises_error(self):
        with self.assertRaises(FileNotFoundError):
            convert_file("missing.md", "out.html")

    def test_non_markdown_extension_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "input.txt"
            source.write_text("hello", encoding="utf-8")
            with self.assertRaises(ValueError):
                convert_file(source, Path(temp) / "output.html")


if __name__ == "__main__":
    unittest.main()
