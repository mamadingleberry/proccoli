"""The user guide in the browser view: its Markdown made into HTML with
everything escaped, links kept only where they're safe, the flowchart
as words, and the guide's own pages, pictures and links. No display."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from proccoli.web import guide, markdown  # noqa: E402
from proccoli.web.guide import Guide  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


def body(text, **mappers):
    return markdown.to_html(text, **mappers).body


class MarkdownTest(unittest.TestCase):
    def test_headings_get_githubs_anchors_and_the_first_is_the_title(self):
        page = markdown.to_html("# Getting *started*\n\n## Files & privacy\n\n## Files & privacy")
        self.assertEqual(page.title, "Getting started")
        self.assertIn('<h1 id="getting-started">Getting <em>started</em></h1>', page.body)
        self.assertIn('<h2 id="files--privacy">Files &amp; privacy</h2>', page.body)
        self.assertIn('id="files--privacy-1"', page.body)

    def test_every_piece_of_text_is_escaped(self):
        out = body('<script>alert(1)</script>\n\n`<b>` and **<i>**\n\n| <x> |\n|---|\n| "y" |')
        self.assertNotIn("<script", out)
        self.assertNotIn("<b>", out)
        self.assertNotIn("<i>", out)
        self.assertNotIn("<x>", out)
        self.assertIn("&lt;script&gt;", out)

    def test_links_are_kept_only_where_safe(self):
        out = body("[a](https://x.org) [b](javascript:alert(1)) [c](mailto:x@y) [d](#here)")
        self.assertIn('<a href="https://x.org" rel="noopener noreferrer">a</a>', out)
        self.assertNotIn("javascript", out)
        self.assertIn('href="mailto:x@y"', out)
        self.assertIn('href="#here"', out)

    def test_a_mapper_that_gives_an_unsafe_link_is_ignored(self):
        out = body("[a](x.md)", link=lambda _u: "javascript:alert(1)")
        self.assertEqual(out, "<p>a</p>")
        out = body("[a](x.md)", link=lambda _u: "/guide/x")
        self.assertIn('<a href="/guide/x">a</a>', out)

    def test_a_picture_without_an_address_is_its_description(self):
        self.assertEqual(body("![The <window>](x.png)"), "<p>The &lt;window&gt;</p>")
        out = body('<img src="a.png" alt="A">', picture=lambda u: "/guide/" + u)
        self.assertIn('<img src="/guide/a.png" alt="A" loading="lazy">', out)

    def test_lists_nest_and_keep_their_code(self):
        out = body("1. One\n   - inner\n2. Two\n\n   ```sh\n   make run\n   ```\n")
        self.assertTrue(out.startswith("<ol>"))
        self.assertIn("<ul><li>inner</li></ul>", out)
        self.assertIn("<pre><code>make run</code></pre>", out)
        self.assertEqual(out.count("<li>"), 3)

    def test_a_numbered_list_keeps_its_start(self):
        self.assertIn('<ol start="3">', body("3. Three\n4. Four"))

    def test_tables_and_quotes(self):
        out = body("| A | B \\| C |\n|---|:--:|\n| *x* | `y` |\n\n> Note: **this**")
        self.assertIn("<th>B | C</th>", out)
        self.assertIn("<td><em>x</em></td><td><code>y</code></td>", out)
        self.assertIn("<blockquote><p>Note: <strong>this</strong></p></blockquote>", out)

    def test_a_flowchart_becomes_its_arrows(self):
        chart = ('```mermaid\nflowchart LR\n  A["the recorder<br/>proccoli"]\n'
                 '  B[("history")]\n  A -- "writes" --> B\n  B -. "read" .-> C\n  A --> C\n```')
        out = body(chart)
        self.assertIn('<ul class="diagram">', out)
        self.assertIn("<li>the recorder → history: writes</li>", out)
        self.assertIn("<li>history → C: read</li>", out)
        self.assertIn("<li>the recorder → C</li>", out)

    def test_other_code_blocks_stay_as_code(self):
        self.assertIn("<pre><code>a &lt; b</code></pre>", body("```\na < b\n```"))
        self.assertEqual(markdown.flowchart(["sequenceDiagram"]), [])


class GuideTest(unittest.TestCase):
    def setUp(self):
        self.guide = Guide(DOCS, "1.4.1")

    def test_every_page_of_the_real_guide_renders_with_nothing_left_over(self):
        self.assertIn("getting-started", self.guide.pages)
        for name in self.guide.pages:
            page = self.guide.answer(guide.PREFIX + name).body.decode()
            self.assertIn("<h1", page, name)
            for leftover in ("**", "](", "&lt;img", "```", "<script"):
                self.assertNotIn(leftover, page, f"{name}: {leftover}")

    def test_links_go_to_the_guides_addresses(self):
        here = guide.PAGES
        self.assertEqual(self.guide.link(here, "../USER-GUIDE.md#x"), "/guide/#x")
        self.assertEqual(self.guide.link(here, "devices.md#gpus"), "/guide/devices#gpus")
        self.assertEqual(self.guide.link("", "user-guide/terminal.md"), "/guide/terminal")
        self.assertEqual(self.guide.link(here, "https://a.org"), "https://a.org")

    def test_the_rest_of_the_repository_is_on_github_at_this_version(self):
        self.assertEqual(self.guide.link("", "../SECURITY.md"),
                         f"{guide.REPOSITORY}/blob/v1.4.1/SECURITY.md")
        self.assertIsNone(self.guide.link("", "../../etc/passwd"))
        self.assertIsNone(self.guide.link("", "/etc/passwd"))

    def test_the_readme_is_a_page_of_the_guide(self):
        self.assertEqual(self.guide.link("", "../README.md"), "/guide/readme")
        self.assertEqual(self.guide.link(guide.PAGES, "../../README.md#help"), "/guide/readme#help")
        page = self.guide.answer("/guide/readme").body.decode()
        self.assertIn('src="/guide/screenshots/overview-light.png"', page)
        self.assertIn('href="/guide/getting-started#installing"', page)
        self.assertIn('href="/guide/"', page)
        self.assertIn(f'href="{guide.REPOSITORY}/blob/v1.4.1/SECURITY.md"', page)

    def test_the_readmes_links_into_docs_are_the_guides(self):
        here = guide.README_HERE
        self.assertEqual(self.guide.link(here, "docs/user-guide/browser.md"), "/guide/browser")
        self.assertEqual(self.guide.picture(here, "docs/screenshots/processes-light.png"),
                         "/guide/screenshots/processes-light.png")
        self.assertIsNone(self.guide.picture(here, "data/icons/logo.svg"))

    def test_without_a_readme_its_link_stays_on_github(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / guide.INDEX).write_text("# Guide\n", encoding="utf-8")
            alone = Guide(Path(tmp), "2")
            self.assertNotIn("readme", alone.pages)
            self.assertEqual(alone.link("", "../README.md"),
                             f"{guide.REPOSITORY}/blob/v2/README.md")

    def test_only_the_guides_pictures_have_addresses(self):
        name = next(iter(self.guide.pictures))
        self.assertEqual(self.guide.picture(guide.PAGES, f"../screenshots/{name}"),
                         f"/guide/screenshots/{name}")
        self.assertIsNone(self.guide.picture(guide.PAGES, "../screenshots/none.png"))
        self.assertIsNone(self.guide.picture("", "../data/icon.png"))

    def test_nothing_outside_the_guide_is_answered(self):
        for path in ("/guide/../README", "/guide/screenshots/../USER-GUIDE.md", "/other",
                     "/guide/user-guide/terminal.md", "/guide/screenshots/"):
            self.assertIsNone(self.guide.answer(path), path)

    def test_found_installed_or_in_a_checkout(self):
        package = ROOT / "src" / "proccoli"
        places = guide.candidates(package)
        self.assertEqual(guide.find(places), DOCS)
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(guide.find([Path(tmp)]))

    def test_the_pictures_an_install_copies_are_the_ones_shown(self):
        used = guide.used_pictures(DOCS)
        self.assertTrue(used)
        self.assertTrue(all((DOCS / p).is_file() for p in used))
        self.assertLess(len(used), len(self.guide.pictures) + 1)


if __name__ == "__main__":
    unittest.main()
