import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_resources as sync


def repo(name="Owner/GrokBot-Guide", stars=20, **kwargs):
    data = {
        "full_name": name,
        "name": name.split("/")[-1],
        "stargazers_count": stars,
        "forks_count": 2,
        "pushed_at": "2026-12-26T20:00:00Z",
        "description": "Grok Bot tutorial",
        "license": {"spdx_id": "MIT"},
        "archived": False,
        "fork": False,
        "private": False,
        "topics": ["grok-bot"],
    }
    data.update(kwargs)
    return data


class CanonicalizationTests(unittest.TestCase):
    def test_tracking_and_trailing_slashes(self):
        self.assertEqual(
            sync.canonicalize("HTTPS://Example.COM:443/Guide/?utm_source=x&ref=a&fbclid=b&s=1&t=2&id=7#part"),
            "https://example.com/Guide?id=7",
        )

    def test_github_repository_normalization(self):
        expected = "https://github.com/owner/repo"
        for url in (
            "https://github.com/Owner/Repo/",
            "http://www.github.com/OWNER/repo.git",
            "https://github.com/Owner/Repo?utm_campaign=test",
        ):
            self.assertEqual(sync.canonicalize(url), expected)
        self.assertEqual(
            sync.canonicalize("https://github.com/Owner/Repo/blob/main/README.md"),
            "https://github.com/Owner/Repo/blob/main/README.md",
        )

    def test_official_markdown_and_invalid_urls(self):
        self.assertEqual(
            sync.canonicalize("https://docs.grok.com/grok-bot/overview.md"),
            "https://docs.grok.com/grok-bot/overview",
        )
        for url in ("javascript:alert(1)", "file:///tmp/a", "https://user:pass@example.com"):
            with self.assertRaises(ValueError):
                sync.canonicalize(url)


class DeduplicationTests(unittest.TestCase):
    def test_curated_content_wins_in_either_order(self):
        curated = {
            "url": "https://github.com/Owner/GrokBot-Guide",
            "title": "精选教程",
            "summary": "人工整理的中文简介",
            "category": "books",
            "source": "curated",
        }
        discovered = sync.discovered_entry(repo(stars=42))
        for entries in ([curated, discovered], [discovered, curated]):
            merged = sync.merge_entries(entries)
            self.assertEqual(len(merged), 1)
            item = next(iter(merged.values()))
            self.assertEqual(item["summary"], "人工整理的中文简介")
            self.assertEqual(item["category"], "books")
            self.assertEqual(item["github"]["stars"], 42)

    def test_official_parser_filters_other_products(self):
        text = "\n".join([
            "## Grok Bot",
            "- [Get started — Overview](https://docs.grok.com/grok-bot/overview.md)",
            "- [Plans](https://docs.grok.com/x-subscription/grok-bot.md)",
            "## Grok Build",
            "- [Build](https://docs.grok.com/build/overview.md)",
            "- [External](https://example.com/grok-bot/test)",
        ])
        parsed = sync.parse_official_docs(text, {})
        self.assertEqual(
            [e["url"] for e in parsed],
            ["https://docs.grok.com/grok-bot/overview", "https://docs.grok.com/x-subscription/grok-bot"],
        )

    def test_discovery_filters(self):
        config = {
            "min_stars": 10,
            "exclude_repos": ["xianyu110/grokbot"],
            "exclude_pattern": "alternative",
        }
        self.assertTrue(sync.relevant_repo(repo(), config))
        for data in (
            repo(fork=True),
            repo(archived=True),
            repo(stars=9),
            repo("Xianyu110/GrokBot"),
            repo(description="An open-source Grok Bot alternative"),
            repo("Other/Project", description="A general editor", topics=[]),
        ):
            self.assertFalse(sync.relevant_repo(data, config), data)


class LinkCheckTests(unittest.TestCase):
    def test_status_classification(self):
        cases = [
            (200, "alive"),
            (404, "dead"),
            (410, "dead"),
            (403, "unknown"),
            (429, "unknown"),
            (500, "unknown"),
            (0, "unknown"),
        ]
        for status, expected in cases:
            with self.subTest(status=status):
                with patch.object(sync, "request", return_value=(status, b"")):
                    self.assertEqual(sync.check_link("https://example.com")[0], expected)

    def test_head_failure_confirmed_by_get(self):
        with patch.object(sync, "request", side_effect=[(404, b""), (200, b"")]) as request:
            self.assertEqual(sync.check_link("https://example.com")[0], "alive")
            self.assertEqual([c.kwargs["method"] for c in request.call_args_list], ["HEAD", "GET"])


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "data").mkdir()
        self.config = {
            "official_docs": {"index_url": "https://docs.grok.com/llms.txt"},
            "curated": [
                {"url": "https://example.com/dead", "title": "失效", "summary": "测试", "category": "community"},
                {"url": "https://example.com/blocked", "title": "受限", "summary": "测试", "category": "community"},
                {"url": "https://github.com/Owner/GrokBot-Guide", "title": "精选", "summary": "精选简介", "category": "books"},
                {"url": "https://github.com/Owner/Deleted", "title": "已删除", "summary": "测试", "category": "books"},
            ],
            "github_search": {"min_stars": 10, "exclude_repos": ["xianyu110/grokbot"], "max_discovered": 40},
        }
        (self.root / "data/sources.json").write_text(json.dumps(self.config), encoding="utf-8")
        self.statuses = {
            "https://example.com/dead": 404,
            "https://example.com/blocked": 403,
            "https://github.com/owner/deleted": 404,
        }

    def fake_request(self, url, method="GET", api=False, body=True):
        return self.statuses.get(url, 200), b""

    def fake_json(self, url):
        if url.endswith("/owner/deleted"):
            return 404, None
        return 200, repo(stars=99)

    def run_sync(self, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return self._run_sync(*args, **kwargs)

    def _run_sync(self, day="2026-12-27", docs=None):
        if docs is None:
            docs = "## Grok Bot\n- [Overview](https://docs.grok.com/grok-bot/overview.md)"
        discovered = repo("Other/grokbot-tools", stars=30)
        with patch.object(sync, "fetch_text", return_value=docs), \
             patch.object(sync, "discover", return_value=({"other/grokbot-tools": discovered}, True)), \
             patch.object(sync, "fetch_json", side_effect=self.fake_json), \
             patch.object(sync, "request", side_effect=self.fake_request):
            return sync.sync(self.root, today=day)

    def snapshot(self):
        return {
            name: (self.root / name).read_bytes()
            for name in ("data/resources.json", "data/retired.json", "docs/awesome-index.md")
        }

    def test_retirement_retention_determinism_and_recovery(self):
        active, retired = self.run_sync()
        active_urls = {e["url"] for e in active}
        self.assertIn("https://example.com/blocked", active_urls)
        self.assertIn("https://github.com/other/grokbot-tools", active_urls)
        self.assertEqual(
            {e["url"] for e in retired},
            {"https://example.com/dead", "https://github.com/owner/deleted"},
        )
        self.assertTrue(all(e["retired_at"] == "2026-12-27" and e["reason"] for e in retired))
        curated = next(e for e in active if e["url"] == "https://github.com/owner/grokbot-guide")
        self.assertEqual(curated["summary"], "精选简介")
        self.assertEqual(curated["github"]["stars"], 99)
        self.assertEqual([e["url"] for e in active], sorted(active_urls))

        before = self.snapshot()
        self.run_sync(day="2026-12-28")
        self.assertEqual(before, self.snapshot())

        self.statuses["https://example.com/dead"] = 429
        active, retired = self.run_sync(day="2026-12-29")
        self.assertIn("https://example.com/dead", {e["url"] for e in retired})

        self.statuses["https://example.com/dead"] = 200
        active, retired = self.run_sync(day="2026-12-30")
        self.assertIn("https://example.com/dead", {e["url"] for e in active})
        self.assertNotIn("https://example.com/dead", {e["url"] for e in retired})

    def test_partial_failure_preserves_previous_resources(self):
        self.run_sync()
        with patch.object(sync, "fetch_text", return_value=None), \
             patch.object(sync, "discover", return_value=({}, False)):
            before = self.snapshot()
            with self.assertRaises(RuntimeError):
                sync.sync(self.root)
            self.assertEqual(before, self.snapshot())

        with patch.object(sync, "fetch_text", return_value=None), \
             patch.object(sync, "discover", return_value=({}, True)), \
             patch.object(sync, "fetch_json", return_value=(403, None)), \
             patch.object(sync, "request", return_value=(429, b"")):
            active, _ = sync.sync(self.root, today="2026-12-28")
        self.assertIn("https://docs.grok.com/grok-bot/overview", {e["url"] for e in active})
        curated = next(e for e in active if e["url"] == "https://github.com/owner/grokbot-guide")
        self.assertEqual(curated["github"]["stars"], 99)


class MarkdownTests(unittest.TestCase):
    def test_render_categories_metadata_and_escaping(self):
        entry = sync.discovered_entry(repo())
        entry["summary"] = "中文 | 简介" + chr(10) + "<script>alert(1)</script>"
        rendered = sync.render_markdown([entry], [])
        for title in sync.CATEGORIES.values():
            self.assertIn("## " + title, rendered)
        self.assertIn("| 20 | 2026-12-27 | MIT |", rendered)
        self.assertIn(chr(92) + "|", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertNotIn("<script>", rendered)
        self.assertEqual(rendered, sync.render_markdown(copy.deepcopy([entry]), []))



class PresentationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "docs").mkdir()
        nl = chr(10)
        self.readme = nl.join([
            "# 主指南", "", "> 教程资源库：[旧入口](docs/awesome-index.md)", "",
            "---", "", "## 1. 10 分钟上手", "", "保留原有内容。", "",
            "## 18. 附录：来源与图床链接", "",
        ])
        (self.root / "README.md").write_text(self.readme, encoding="utf-8")
        (self.root / "docs/guide.md").write_text(self.readme, encoding="utf-8")
        self.home = nl.join([
            "<html><head><style>body{color:white}</style></head><body>",
            '  <section class="hero">主指南</section>',
            '  <aside class="toc">目录</aside>',
            "<article>原有章节</article></body></html>", "",
        ])
        # Match the homepage structure used by the site.
        self.home = self.home.replace(
            '  <section class="hero">主指南</section>',
            '  <section class="hero">主指南' + nl + "  </section>",
        )
        (self.root / "docs/index.html").write_text(self.home, encoding="utf-8")
        self.resources = [
            sync.discovered_entry(repo("KinGao294/grok-bot-orange-book", stars=202)),
            {
                "url": "https://docs.grok.com/grok-bot/overview",
                "title": "官方概览",
                "summary": "官方文档",
                "category": "official",
                "source": "curated",
            },
        ]
        self.resources[0]["source"] = "curated"

    def write_outputs(self):
        outputs = sync.presentation_outputs(self.root, self.resources, [])
        for path, content in outputs.items():
            path.write_text(content, encoding="utf-8")
        return outputs

    def test_readme_block_updates_and_preserves_content(self):
        self.write_outputs()
        first = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertEqual(first.count(sync.START_MARKER), 1)
        self.assertEqual(first.count(sync.END_MARKER), 1)
        self.assertIn("当前收录 **2** 条有效资源", first)
        self.assertIn("| 202 | 2026-12-27 |", first)
        self.assertIn("(docs/awesome-index.md)", first)
        self.assertIn("https://grokbotai.asia/awesome-index.html", first)
        self.assertTrue(first.startswith("# 主指南"))
        self.assertTrue(first.endswith(self.readme[self.readme.index("---"):]))

        self.resources[0]["github"]["stars"] = 250
        self.write_outputs()
        second = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("| 250 | 2026-12-27 |", second)
        self.assertNotIn("| 202 |", second)
        self.assertEqual(second.count(sync.START_MARKER), 1)
        self.assertEqual(self.write_outputs()[self.root / "README.md"], second)

        home = (self.root / "docs/index.html").read_text(encoding="utf-8")
        self.assertIn("浏览全部 2 条资源", home)
        self.assertIn("<article>原有章节</article>", home)
        self.assertIn("当前收录 **2**", (self.root / "docs/guide.md").read_text(encoding="utf-8"))

    def test_invalid_markers_fail_without_overwriting(self):
        broken = "# 主指南" + chr(10) + sync.START_MARKER + chr(10) + "保留内容"
        with self.assertRaises(RuntimeError):
            sync.replace_managed_block(broken, "新内容", "markdown")

    def test_catalog_html_generation(self):
        self.resources[0]["summary"] = '<script>alert("x")</script>'
        outputs = self.write_outputs()
        page = outputs[self.root / "docs/awesome-index.html"]
        self.assertIn("body{color:white}", page)
        self.assertIn('href="index.html"', page)
        self.assertIn('id="resource-search"', page)
        self.assertIn('data-filter="official"', page)
        self.assertIn("★ 202 Stars", page)
        self.assertIn("2026-12-27", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn('<script>alert("x")</script>', page)
        for title in sync.CATEGORIES.values():
            self.assertIn(title, page)
        self.assertEqual(page, sync.presentation_outputs(self.root, self.resources, [])[self.root / "docs/awesome-index.html"])

if __name__ == "__main__":
    unittest.main()
