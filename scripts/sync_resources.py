#!/usr/bin/env python3
"""Sync, deduplicate and verify the Grok Bot tutorial catalog.

Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import copy
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JST = timezone(timedelta(hours=9))
USER_AGENT = "Mozilla/5.0 (compatible; grokbot-resource-sync/1.0; +https://github.com/xianyu110/grokbot)"
TIMEOUT = 12
WORKERS = 12

CATEGORIES = {
    "official": "官方文档与指南",
    "books": "开源书籍与深度手册",
    "templates": "配方与模板库",
    "directories": "生态导航与目录",
    "community": "社区实战与新发现仓库",
}
PRIORITY = {"curated": 0, "official": 1, "discovered": 2}
TRACKING = {"ref", "fbclid", "gclid", "dclid", "msclkid", "igshid", "mc_cid", "mc_eid", "s", "t"}

DOC_SUMMARIES = {
    "overview": "介绍 Grok Bot 的基本能力，以及 Bot 共享的持久云端电脑。",
    "get-started": "从创建第一个 Bot 开始，完成并检查第一次任务。",
    "use-cases": "浏览适合交给 Grok Bot 处理的典型使用场景。",
    "how-grok-bot-works": "了解 Grok Bot 的工作方式和核心概念。",
    "bots": "创建、配置和管理自己的 Bot。",
    "chat-and-collaboration": "学习与 Bot 对话，以及多个 Bot 之间的协作方式。",
    "files-and-results": "了解如何提供文件、接收和检查 Bot 交付的结果。",
    "pages": "了解 Grok Bot 的 Pages 功能。",
    "make-and-share-a-page": "学习创建页面并与他人分享。",
    "apps": "了解如何使用 Grok Bot 构建和管理应用。",
    "computer-and-apps": "了解云端电脑、浏览器和应用的使用方法。",
    "skills-routines-and-automations": "将重复任务保存为 Skill，并通过 Routine 自动执行。",
    "initiative": "了解 Bot 主动发起任务的行为及相关控制方式。",
    "approvals-security-and-privacy": "设置审批边界，了解安全和隐私相关规则。",
    "vault": "了解 Vault 和安全登录的使用方法。",
    "team-bots": "了解供团队共同使用的 Team Bots。",
    "create-a-team-bot": "学习创建团队 Bot 并分享给团队成员。",
    "slack": "了解如何在 Slack 中使用和连接 Grok Bot。",
    "microsoft-teams": "了解如何在 Microsoft Teams 中使用 Grok Bot。",
    "meetings": "了解 Grok Bot 的会议相关功能。",
    "tag-on-x": "了解如何在 X 上通过提及 Bot 发起交互。",
    "mobile": "了解如何在移动设备上使用 Grok Bot。",
    "teams-and-enterprises": "面向团队和企业管理员的管理概览。",
    "single-tenant": "了解企业单租户部署方式。",
    "deployment": "了解如何在组织内部署 Grok Bot。",
    "identity-and-access": "管理企业用户身份和访问权限。",
    "computers": "管理组织内 Bot 使用的电脑。",
    "security": "查看企业安全设置和相关文档。",
    "security/network-and-connectivity": "了解企业网络和连接配置。",
    "security/bot-computers": "了解企业环境中 Bot 电脑的安全设置。",
    "security/data-and-privacy": "了解企业数据和隐私保护设置。",
    "security/approvals-and-auto-review": "配置企业审批和自动审查规则。",
    "security/logging-and-audit": "了解日志记录和审计功能。",
    "security/recommended-configuration": "查看官方推荐的企业配置。",
    "inference-hooks": "了解推理钩子的配置和用途。",
    "private-networks": "了解私有网络连接方式。",
    "proxies": "了解 TLS 检查代理的相关配置。",
    "okta-fastpass": "了解 Okta Verify 和 FastPass 的相关设置。",
    "settings-and-notifications": "管理 Grok Bot 设置和通知。",
    "routine-triggers": "了解启动 Routine 的各类触发条件。",
    "mcp": "了解 MCP 支持以及如何连接外部工具。",
    "deep-links": "了解如何通过深度链接打开 Grok Bot 功能。",
    "troubleshooting": "排查 Grok Bot 使用过程中遇到的问题。",
    "faq": "查看官方对常见问题的解答。",
}


def canonicalize(url: str) -> str:
    """Return a stable HTTP(S) URL suitable for deduplication."""
    url = html.unescape(url.strip())
    parts = urllib.parse.urlsplit(url)
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https") or not parts.hostname:
        raise ValueError(f"Unsupported URL: {url}")
    if parts.username or parts.password:
        raise ValueError("URLs containing credentials are not supported")
    host = parts.hostname.lower()
    port = parts.port
    if host == "www.github.com":
        host = "github.com"
    netloc = f"[{host}]" if ":" in host else host
    if port and not ((scheme == "http" and port == 80) or (scheme == "https" and port == 443)):
        netloc += f":{port}"

    path = parts.path or ""
    segments = [s for s in path.split("/") if s]
    if host == "github.com" and len(segments) == 2:
        owner, repo = segments
        if repo.lower().endswith(".git"):
            repo = repo[:-4]
        path = f"/{owner}/{repo}".lower()
        scheme = "https"
    elif host == "docs.grok.com" and path.endswith(".md"):
        path = path[:-3]
        if path.endswith("/index"):
            path = path[:-6]

    path = path.rstrip("/")
    query = []
    for part in parts.query.split("&"):
        if not part:
            continue
        key = urllib.parse.unquote_plus(part.split("=", 1)[0]).lower()
        if key.startswith("utm_") or key in TRACKING:
            continue
        query.append(part)
    query.sort()

    path = urllib.parse.quote(path, safe="/%:@!$&'*+,;=-._~")
    encoded_query = urllib.parse.quote("&".join(query), safe="/%:@!$&'*+,;=?-._~[]")
    return urllib.parse.urlunsplit((scheme, netloc, path, encoded_query, ""))


def github_repo(url: str) -> str | None:
    parts = urllib.parse.urlsplit(url)
    if (parts.hostname or "").lower() in ("github.com", "www.github.com"):
        segments = [s for s in parts.path.split("/") if s]
        if len(segments) == 2:
            repo = segments[1]
            if repo.lower().endswith(".git"):
                repo = repo[:-4]
            return f"{segments[0]}/{repo}"
    return None


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Never forward API credentials to another host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None:
            old = urllib.parse.urlsplit(req.full_url)
            target = urllib.parse.urlsplit(newurl)
            if (old.scheme, old.netloc.lower()) != (target.scheme, target.netloc.lower()):
                new.remove_header("Authorization")
        return new


OPENER = urllib.request.build_opener(SafeRedirectHandler())


def request(url: str, method: str = "GET", api: bool = False, body: bool = True):
    """Return (status, bytes). Status 0 means a network error."""
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if api:
        if urllib.parse.urlsplit(url).hostname != "api.github.com":
            raise ValueError("API credentials may only be sent to api.github.com")
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers, method=method)
    try:
        with OPENER.open(req, timeout=TIMEOUT) as response:
            data = response.read(5_000_000) if body else b""
            return response.status, data
    except urllib.error.HTTPError as exc:
        code = exc.code
        exc.close()
        return code, b""
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return 0, b""


def warn(message: str) -> None:
    prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") else "Warning: "
    print(prefix + message, file=sys.stderr)


def fetch_text(url: str) -> str | None:
    status = 0
    for attempt in range(2):
        status, data = request(url)
        if status == 200:
            try:
                return data.decode("utf-8-sig")
            except UnicodeDecodeError:
                break
        if status in (401, 403, 404, 410, 429):
            break
        if attempt == 0:
            time.sleep(1)
    warn(f"无法获取 {url}（HTTP {status}），保留已有数据。")
    return None


def fetch_json(url: str):
    status = 0
    for attempt in range(2):
        status, data = request(url, api=True)
        if status == 200:
            try:
                return status, json.loads(data.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return 0, None
        if status in (500, 502, 503, 504, 0) and attempt == 0:
            time.sleep(1)
            continue
        break
    return status, None


def parse_official_docs(text: str, config: dict) -> list[dict]:
    entries = []
    section = ""
    wanted = config.get("section", "Grok Bot").strip().lower()
    prefix = config.get("path_prefix", "/grok-bot").rstrip("/")
    for line in text.splitlines():
        if line.startswith("# ") or line.startswith("## "):
            section = line.lstrip("#").strip().lower()
            continue
        item = line.strip()
        if not (item.startswith("- [") or item.startswith("* [")):
            continue
        item = item[3:]
        if "](" not in item:
            continue
        title, raw = item.split("](", 1)
        if ")" not in raw:
            continue
        raw = raw.split(")", 1)[0].strip()
        if not title or not raw.startswith(("https://", "http://")):
            continue
        try:
            url = canonicalize(raw)
        except ValueError:
            continue
        parts = urllib.parse.urlsplit(url)
        if parts.hostname != "docs.grok.com":
            continue
        in_path = parts.path == prefix or parts.path.startswith(prefix + "/")
        if not in_path and section != wanted:
            continue
        short = title.split(" — ")[-1].strip()
        slug = parts.path[len(prefix) + 1:] if in_path else ""
        summary = DOC_SUMMARIES.get(slug)
        if not summary:
            if "x-subscription/grok-bot-sign-in" in parts.path:
                summary = "了解 The X Subscription 用户如何登录 Grok Bot。"
            elif "x-subscription/referral-program" in parts.path:
                summary = "了解官方推荐好友计划的相关说明。"
            elif "x-subscription/grok-bot" in parts.path:
                summary = "了解 The X Subscription 中包含的 Grok Bot 权益。"
            else:
                summary = f"Grok Bot 官方文档：{short}。"
        entries.append({
            "url": url,
            "title": short if short.lower().startswith("grok bot") else f"Grok Bot：{short}",
            "summary": summary,
            "category": "official",
            "tags": ["官方文档"],
            "source": "official",
        })
    return entries


def repo_metadata(data: dict) -> dict:
    lic = data.get("license") or {}
    license_id = lic.get("spdx_id") or lic.get("key")
    if license_id in ("NOASSERTION", "other"):
        license_id = "自定义/未识别"
    return {
        "full_name": data.get("full_name"),
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "pushed_at": data.get("pushed_at"),
        "description": data.get("description") or "",
        "license": license_id,
        "archived": bool(data.get("archived", False)),
    }


BOT_RE = re.compile(r"grok[\s_-]*bots?", re.I)


def relevant_repo(data: dict, config: dict) -> bool:
    name = data.get("full_name") or ""
    excluded = {x.lower() for x in config.get("exclude_repos", [])}
    if not name or name.lower() in excluded:
        return False
    if data.get("private"):
        return False
    if config.get("exclude_forks", True) and data.get("fork"):
        return False
    if config.get("exclude_archived", True) and (data.get("archived") or data.get("disabled")):
        return False
    if (data.get("stargazers_count") or 0) < config.get("min_stars", 10):
        return False

    repo_name = data.get("name") or name.split("/")[-1]
    description = (data.get("description") or "").strip()
    topics = [str(t).lower() for t in data.get("topics") or []]
    text = f"{repo_name} {description}"
    exclude_pattern = config.get("exclude_pattern")
    if exclude_pattern and re.search(exclude_pattern, text, re.I):
        return False
    if not description:
        return False

    named = bool(BOT_RE.search(repo_name))
    prefixes = {
        "a", "an", "the", "my", "your", "curated", "awesome", "collection", "of",
        "list", "library", "set", "ready-to-use", "public", "community",
        "open-source", "unofficial", "bilingual", "chinese", "searchable",
    }
    remaining = description.lower()
    for prefix in ("中文", "精选", "开源"):
        if remaining.startswith(prefix):
            remaining = remaining[len(prefix):].lstrip()
    words = remaining.split()
    while words and words[0] in prefixes:
        words.pop(0)
    leading = bool(BOT_RE.match(" ".join(words)))
    targeted = bool(re.search(r"\b(?:for|with)\s+grok[\s_-]*bots?\b", description[:100], re.I))
    has_topic = any(t in ("grok-bot", "grokbot", "grok-bots") for t in topics)
    if not (named or leading or (targeted and has_topic)):
        return False
    if re.search(r"(?:^|[-_])open[-_]?grok|^opengrok", repo_name, re.I):
        return False
    return True


def chinese_summary(data: dict) -> str:
    description = data.get("description") or ""
    parts = re.split(r" [|/—] ", description)
    for part in parts:
        part = part.strip()
        chinese = len(re.findall(r"[一-鿿]", part))
        if chinese >= 4 and chinese * 4 >= len(part.replace(" ", "")):
            return part if len(part) <= 120 else part[:119].rstrip() + "…"
    text = f"{data.get('name', '')} {description}".lower()
    rules = [
        (r"tutorial|guide|handbook|course|learn|book", "介绍 Grok Bot 使用方法的社区教程。"),
        (r"awesome|directory|catalog|curated list", "汇总 Grok Bot 相关资源的社区目录。"),
        (r"template|profile|playbook|recipe|prompt", "提供 Grok Bot 模板、角色配置或提示词的社区项目。"),
        (r"skill", "为 Grok Bot 扩展任务能力的社区 Skill 项目。"),
        (r"mcp|bridge|relay|gateway|plugin|integration", "连接 Grok Bot 与其他工具或平台的社区集成项目。"),
        (r"cli|sdk|tui|terminal", "用于操作或管理 Grok Bot 的社区开发工具。"),
        (r"memory|brain|backup", "帮助 Grok Bot 保存和整理工作信息的社区项目。"),
    ]
    for pattern, summary in rules:
        if re.search(pattern, text):
            return summary
    return "与 Grok Bot 相关的社区工具或实践项目。"


def discovered_entry(data: dict) -> dict:
    return {
        "url": canonicalize(f"https://github.com/{data['full_name']}"),
        "title": data["full_name"],
        "summary": chinese_summary(data),
        "category": "community",
        "tags": ["自动发现"],
        "source": "discovered",
        "github": repo_metadata(data),
    }


def merge_entries(entries: list[dict]) -> dict[str, dict]:
    """Merge by canonical URL; curated editorial content always wins."""
    result: dict[str, dict] = {}
    for raw in entries:
        entry = copy.deepcopy(raw)
        key = canonicalize(entry["url"])
        entry["url"] = key
        entry.setdefault("source", "curated")
        if key not in result:
            result[key] = entry
            continue
        old = result[key]
        if PRIORITY.get(entry["source"], 9) < PRIORITY.get(old["source"], 9):
            winner, loser = entry, old
        else:
            winner, loser = old, entry
        merged = copy.deepcopy(loser)
        merged.update(copy.deepcopy(winner))
        result[key] = merged
    return result


def check_link(url: str) -> tuple[str, str]:
    """Classify a link as alive, dead or unknown."""
    status, _ = request(url, method="HEAD", body=False)
    if 200 <= status < 400:
        return "alive", f"HTTP {status}"
    # Some servers reject HEAD or return misleading errors; confirm with GET.
    status, _ = request(url, method="GET", body=False)
    if 200 <= status < 400:
        return "alive", f"HTTP {status}"
    if status in (404, 410):
        return "dead", f"HTTP {status}"
    if status == 0:
        return "unknown", "网络错误或超时"
    return "unknown", f"HTTP {status}"


def load_json(path: Path, default):
    if not path.exists():
        return copy.deepcopy(default)
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def dump_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def md(value) -> str:
    text = re.sub(r"\s+", " ", str(value if value is not None else "")).strip()
    text = html.escape(text, quote=False)
    for char in (chr(92), "|", "[", "]", chr(96), "*", "_"):
        text = text.replace(char, chr(92) + char)
    return text


def link(entry: dict) -> str:
    return f"[{md(entry.get('title') or entry['url'])}]({entry['url']})"


def local_date(value: str | None) -> str:
    if not value:
        return "—"
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(JST).strftime("%Y-%m-%d")
    except ValueError:
        return "—"


def catalog_order(entry: dict):
    categories = list(CATEGORIES)
    category = entry.get("category", "community")
    return (
        categories.index(category) if category in categories else len(categories),
        PRIORITY.get(entry.get("source"), 9),
        -int((entry.get("github") or {}).get("stars") or 0),
        entry["url"],
    )


def render_markdown(resources: list[dict], retired: list[dict]) -> str:
    base = "https://github.com/xianyu110/grokbot/blob/main/"
    lines = [
        "# Grok Bot 教程与资源索引",
        "",
        "[返回主指南](https://github.com/xianyu110/grokbot#readme) · [在线网站](https://grokbotai.asia/)",
        "",
        "本页由每日同步任务生成，收录官方文档、精选教程和社区项目。这里只保存简短摘要和原始链接，转载或使用第三方内容前请查看原项目的许可证。",
        "",
        f"当前收录 **{len(resources)}** 条资源，另有 **{len(retired)}** 条失效链接已归档。",
        "",
    ]
    for category, title in CATEGORIES.items():
        count = sum(1 for r in resources if r.get("category") == category)
        lines.append(f"- [{title}](#{title})（{count}）")
    lines.append("")

    for category, title in CATEGORIES.items():
        items = sorted((r for r in resources if r.get("category") == category), key=catalog_order)
        lines.extend([f"## {title}", ""])
        if not items:
            lines.extend(["暂无资源。", ""])
            continue
        lines.extend([
            "| 资源 | Stars | 最后更新（JST） | 许可证 | 简介 |",
            "| --- | ---: | --- | --- | --- |",
        ])
        for entry in items:
            gh = entry.get("github") or {}
            stars = str(gh["stars"]) if gh.get("stars") is not None else "—"
            updated = local_date(gh.get("pushed_at"))
            if github_repo(entry["url"]):
                license_name = gh.get("license")
                if not license_name or license_name == "自定义/未识别":
                    license_name = entry.get("license") or license_name or "未声明"
            else:
                license_name = entry.get("license") or "—"
            summary = md(entry.get("summary", ""))
            if entry.get("source") == "discovered" and gh.get("description"):
                desc = gh["description"]
                current = entry.get("summary", "")
                duplicate = current == desc or (current.endswith("…") and desc.startswith(current[:-1]))
                if not duplicate:
                    if len(desc) > 140:
                        desc = desc[:139].rstrip() + "…"
                    summary += " 原文简介：" + md(desc)
            if gh.get("archived"):
                summary += " **（仓库已归档）**"
            lines.append(f"| {link(entry)} | {stars} | {updated} | {md(license_name)} | {summary} |")
        lines.append("")

    lines.extend([
        "## 维护说明",
        "",
        "- 自动发现的仓库仅经过基本相关性筛选，不代表已逐一实测。",
        f"- 仅当链接返回 HTTP 404/410，或 GitHub 仓库不存在时，才会移入[失效链接归档]({base}data/retired.json)。访问受限、限流和超时不会导致资源下架。",
        f"- 推荐新资源可编辑[资源配置]({base}data/sources.json)并提交 PR。",
        "",
    ])
    return "\n".join(lines)


def discover(config: dict) -> tuple[dict[str, dict], bool]:
    found: dict[str, dict] = {}
    success = True
    searches = config.get("searches") or [{"sort": "stars", "pages": 1}]
    first = True
    for query in config.get("queries", []):
        for search in searches:
            for page in range(1, int(search.get("pages", 1)) + 1):
                if not first:
                    time.sleep(2.1 if os.environ.get("GITHUB_TOKEN") else 6.1)
                first = False
                params = urllib.parse.urlencode({
                    "q": query,
                    "sort": search.get("sort", "stars"),
                    "order": "desc",
                    "per_page": 100,
                    "page": page,
                })
                status, data = fetch_json(f"https://api.github.com/search/repositories?{params}")
                if status != 200 or not isinstance(data, dict):
                    warn(f"GitHub 搜索失败（HTTP {status}）：{query}；保留已有发现结果。")
                    success = False
                    break
                items = data.get("items") or []
                for item in items:
                    if relevant_repo(item, config):
                        found[item["full_name"].lower()] = item
                if len(items) < 100:
                    break
    return found, success


def sync(root: Path = ROOT, today: str | None = None) -> tuple[list[dict], list[dict]]:
    today = today or datetime.now(JST).strftime("%Y-%m-%d")
    data_dir = root / "data"
    config = load_json(data_dir / "sources.json", None)
    if not isinstance(config, dict):
        raise RuntimeError("缺少有效的 data/sources.json")
    previous = load_json(data_dir / "resources.json", [])
    previous_retired = load_json(data_dir / "retired.json", [])
    old_by_url = {canonicalize(e["url"]): e for e in previous}
    retired_by_url = {canonicalize(e["url"]): e for e in previous_retired}
    search_config = config.get("github_search", {})
    excluded = {x.lower() for x in search_config.get("exclude_repos", [])}

    curated = []
    for item in config.get("curated", []):
        entry = copy.deepcopy(item)
        entry["source"] = "curated"
        curated.append(entry)

    official_config = config["official_docs"]
    docs_text = fetch_text(official_config["index_url"])
    official = parse_official_docs(docs_text, official_config) if docs_text is not None else []
    if docs_text is not None and not official:
        warn("官方文档索引中未找到 Grok Bot 页面，保留已有官方文档。")
    found, search_ok = discover(search_config)

    if not official and not search_ok and not found:
        raise RuntimeError("官方文档和 GitHub 搜索均不可用，本次不修改任何文件。")

    # Current curated configuration is authoritative. Previously discovered
    # resources remain available for rechecking, including retired ones.
    candidates = list(curated) + official
    for name in sorted(found):
        candidates.append(discovered_entry(found[name]))
    historical = list(previous) + [e["resource"] for e in previous_retired]
    for old in historical:
        if old.get("source") in ("official", "discovered"):
            candidates.append(copy.deepcopy(old))

    entries = merge_entries(candidates)
    entries = {
        key: value for key, value in entries.items()
        if (github_repo(key) or "").lower() not in excluded
    }

    repo_keys = sorted(key for key in entries if github_repo(key))

    def get_repo(key: str):
        repo = github_repo(key) or ""
        if repo.lower() in found:
            return key, 200, found[repo.lower()]
        quoted = urllib.parse.quote(repo, safe="/")
        status, data = fetch_json(f"https://api.github.com/repos/{quoted}")
        return key, status, data

    api_results = {}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for key, status, data in pool.map(get_repo, repo_keys):
            api_results[key] = (status, data)

    aliases: dict[str, str] = {}
    for key, (status, data) in api_results.items():
        entry = entries[key]
        if status == 200 and isinstance(data, dict) and data.get("full_name"):
            entry["github"] = repo_metadata(data)
            if entry.get("source") == "discovered":
                entry["summary"] = chinese_summary(data)
                entry["title"] = data["full_name"]
            aliases[key] = canonicalize(f"https://github.com/{data['full_name']}")
        else:
            old = old_by_url.get(key) or (retired_by_url.get(key) or {}).get("resource") or {}
            if "github" not in entry and old.get("github"):
                entry["github"] = copy.deepcopy(old["github"])

    renamed = []
    for key, entry in entries.items():
        entry = copy.deepcopy(entry)
        entry["url"] = aliases.get(key, key)
        renamed.append(entry)
    entries = merge_entries(renamed)
    entries = {
        key: value for key, value in entries.items()
        if (github_repo(key) or "").lower() not in excluded
    }

    resolved_api = dict(api_results)
    for old_key, new_key in aliases.items():
        resolved_api[new_key] = api_results[old_key]

    limit = int(search_config.get("max_discovered", 40))
    for key, entry in list(entries.items()):
        if entry.get("source") != "discovered":
            continue
        status, data = resolved_api.get(key, (None, None))
        if status == 200 and isinstance(data, dict) and not relevant_repo(data, search_config):
            del entries[key]

    def popularity(entry):
        return (-int((entry.get("github") or {}).get("stars") or 0), entry["url"])

    # Keep a small reserve so dead links can be replaced by other candidates.
    discovered = sorted(
        (e for e in entries.values() if e.get("source") == "discovered"),
        key=popularity,
    )
    active_candidates = [e for e in discovered if e["url"] not in retired_by_url]
    for entry in active_candidates[limit + 10:]:
        del entries[entry["url"]]

    def verify(key: str):
        if github_repo(key):
            status, data = resolved_api.get(key, (None, None))
            if status == 200 and isinstance(data, dict):
                if data.get("private"):
                    return key, ("dead", "GitHub 仓库已不再公开")
                return key, ("alive", "GitHub API 200")
            if status in (404, 410):
                web_state, web_reason = check_link(key)
                if web_state == "alive":
                    return key, ("alive", web_reason)
                return key, ("dead", f"GitHub 仓库不存在或已删除（HTTP {status}）")
        return key, check_link(key)

    checks = {}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for key, result in pool.map(verify, sorted(entries)):
            checks[key] = result

    active, retired = [], []
    unknown = 0
    for key in sorted(entries):
        entry = entries[key]
        state, reason = checks[key]
        previous_dead = retired_by_url.get(key)
        if previous_dead is None:
            for old_key, new_key in aliases.items():
                if new_key == key and old_key in retired_by_url:
                    previous_dead = retired_by_url[old_key]
                    break
        if state == "dead":
            if previous_dead and previous_dead.get("reason") == reason:
                retired_at = previous_dead["retired_at"]
            else:
                retired_at = today
            retired.append({
                "url": key,
                "retired_at": retired_at,
                "reason": reason,
                "resource": entry,
            })
        elif state == "unknown" and previous_dead:
            # A transient error does not prove that a retired link recovered.
            saved = copy.deepcopy(previous_dead)
            saved["url"] = key
            saved["resource"] = entry
            retired.append(saved)
            unknown += 1
        else:
            active.append(entry)
            if state == "unknown":
                unknown += 1

    active_discovered = sorted(
        (e for e in active if e.get("source") == "discovered"),
        key=popularity,
    )
    excess = {e["url"] for e in active_discovered[limit:]}
    active = [e for e in active if e["url"] not in excess]

    active.sort(key=lambda e: e["url"])
    retired.sort(key=lambda e: e["url"])
    outputs = {
        data_dir / "resources.json": dump_json(active),
        data_dir / "retired.json": dump_json(retired),
        root / "docs" / "awesome-index.md": render_markdown(active, retired),
    }
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            temp = path.with_name(path.name + ".tmp")
            temp.write_text(content, encoding="utf-8")
            temp.replace(path)

    print(f"同步完成：有效资源 {len(active)}，失效资源 {len(retired)}，暂时无法确认 {unknown}。")
    for key in sorted(checks):
        state, reason = checks[key]
        if state != "alive":
            print(f"  {state}: {key} — {reason}")
    return active, retired


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="仓库根目录")
    args = parser.parse_args()
    try:
        sync(args.root.resolve())
    except (RuntimeError, ValueError, KeyError, OSError) as exc:
        print(f"同步失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
