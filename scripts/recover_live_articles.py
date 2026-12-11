#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从线上 weavefox.work 抓回 10 篇缺失文章的正文，还原为可构建的 Markdown。

只用于恢复仓库里没有源稿、但线上仍在提供的历史文章。
- 标题取页面 <h1>，栏目取 .kicker，摘要取 .lede
- 日期取 sitemap 的 lastmod，缺失时回退
- 正文取 <article class="article">，语义 HTML 转 Markdown
- 已存在的 md 一律跳过
"""
import argparse
import html as htmllib
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "content" / "articles"
BASE = "https://weavefox.work"
FALLBACK_DATE = "2026-12-10"

SLUGS = [
    "builder-4-fuwu-youjian-dingding",
    "builder-7-zhong-xingtai-zenme-xuan",
    "builder-anquan-4-kongzhidian",
    "builder-guihua-moshi-3-buzhou",
    "builder-jineng-fuyong-gongzuoliu",
    "builder-mianfei-ma-3-bianjie",
    "builder-shangxian-5-kongzhidian",
    "builder-shuju-fenxi-7-zhibiao",
    "builder-zidingyi-yuming-3-bianjie",
    "fabu-qian-anquan-saomiao-3-lei",
]

BLOCK_TAGS = {"p", "div", "section"}


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (recovery script)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


class MdConverter(HTMLParser):
    """把文章正文 HTML 转为 Markdown，覆盖站点用到的语义标签。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.list_stack = []      # ("ul"/"ol", counter)
        self.in_pre = False
        self.in_code = False
        self.skip_depth = 0
        self.link_href = None
        self.link_buf = None

    # --- 工具 ---
    def emit(self, text):
        self.out.append(text)

    def flush_block(self):
        buf = "".join(self.out)
        if buf and not buf.endswith("\n\n"):
            self.emit("\n\n")

    def text(self):
        return "".join(self.out).strip("\n")

    # --- 标签 ---
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "nav", "header", "footer"):
            self.skip_depth += 1
            return
        if self.skip_depth:
            return

        if tag in ("h2", "h3", "h4"):
            self.flush_block()
            self.emit("#" * int(tag[1]) + " ")
        elif tag == "p":
            self.flush_block()
        elif tag in ("ul", "ol"):
            self.flush_block()
            self.list_stack.append([tag, 0])
        elif tag == "li":
            self.flush_block()
            indent = "  " * max(0, len(self.list_stack) - 1)
            if self.list_stack and self.list_stack[-1][0] == "ol":
                self.list_stack[-1][1] += 1
                self.emit(f"{indent}{self.list_stack[-1][1]}. ")
            else:
                self.emit(f"{indent}- ")
        elif tag == "strong" or tag == "b":
            self.emit("**")
        elif tag == "em" or tag == "i":
            self.emit("*")
        elif tag == "code":
            if not self.in_pre:
                self.emit("`")
            self.in_code = True
        elif tag == "pre":
            self.flush_block()
            self.emit("```\n")
            self.in_pre = True
        elif tag == "blockquote":
            self.flush_block()
            self.emit("> ")
        elif tag == "a":
            self.link_href = a.get("href")
            self.link_buf = []
        elif tag == "img":
            src = a.get("src") or ""
            alt = a.get("alt") or ""
            if src:
                self.emit(f"\n\n![{alt}]({src})\n\n")
        elif tag == "hr":
            self.flush_block()
            self.emit("---\n\n")
        elif tag == "br":
            self.emit("\n")
        elif tag == "table":
            self.flush_block()
        elif tag == "tr":
            self.emit("|")
        elif tag in ("th", "td"):
            self.emit(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "header", "footer"):
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return

        if tag in ("h2", "h3", "h4"):
            self.flush_block()
        elif tag == "p":
            self.flush_block()
        elif tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            self.flush_block()
        elif tag == "li":
            self.flush_block()
        elif tag in ("strong", "b"):
            self.emit("**")
        elif tag in ("em", "i"):
            self.emit("*")
        elif tag == "code":
            if not self.in_pre:
                self.emit("`")
            self.in_code = False
        elif tag == "pre":
            self.emit("\n```\n\n")
            self.in_pre = False
        elif tag == "blockquote":
            self.flush_block()
        elif tag == "a":
            if self.link_href is not None:
                label = htmllib.unescape("".join(self.link_buf or [])).strip()
                href = self.link_href
                if href.startswith("http://"):
                    href = "https://" + href[len("http://"):]
                if label and href and not label.startswith("http"):
                    self.emit(f"[{label}]({href})")
                elif href:
                    self.emit(f"[{href}]({href})")
            self.link_href = None
            self.link_buf = None
        elif tag == "tr":
            self.emit("|\n")
        elif tag in ("th", "td"):
            self.emit(" |")
        elif tag == "table":
            self.flush_block()

    def handle_data(self, data):
        if self.skip_depth:
            return
        if self.link_buf is not None:
            self.link_buf.append(data)
            return
        if self.in_pre:
            self.emit(data)
            return
        text = re.sub(r"[ \t\r\n]+", " ", data)
        self.emit(text)


def to_markdown(fragment):
    p = MdConverter()
    p.feed(fragment)
    md = p.text()
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


def md_summary(text, limit=150):
    t = re.sub(r"\s+", "", text)
    return t[:limit]


def load_slugs(path: str) -> list:
    """一行一个 slug，忽略空行和 # 注释。"""
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            out.append(s)
    return out


def main():
    ap = argparse.ArgumentParser(description="从线上抓回缺失文章，还原为 Markdown")
    ap.add_argument("--slugs-file", default="",
                    help="slug 列表文件（一行一个）；不传则用内置 SLUGS")
    ap.add_argument("--out", default="",
                    help="输出目录；默认 content/articles")
    args = ap.parse_args()

    slugs = load_slugs(args.slugs_file) if args.slugs_file else SLUGS
    site = Path(args.out).expanduser().resolve() if args.out else SITE
    site.mkdir(parents=True, exist_ok=True)

    sitemap = fetch(f"{BASE}/sitemap.xml")
    dates = dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>(\d{4}-\d{2}-\d{2})", sitemap))
    written, skipped, missing = [], [], []

    for slug in slugs:
        out = site / f"{slug}.md"
        if out.exists():
            skipped.append(slug)
            continue
        try:
            page = fetch(f"{BASE}/articles/{slug}/")
        except Exception as exc:  # noqa: BLE001
            missing.append(f"{slug}: {exc}")
            continue

        title = re.search(r"<h1>(.*?)</h1>", page, re.S)
        kicker = re.search(r'<div class="kicker">(.*?)</div>', page, re.S)
        lede = re.search(r'<p class="lede">(.*?)</p>', page, re.S)
        body = re.search(r'<article class="article">(.*?)</article>', page, re.S)
        if not (title and body):
            missing.append(f"{slug}: 缺少 h1 或正文")
            continue

        title_txt = htmllib.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip()
        tag = htmllib.unescape(re.sub(r"<[^>]+>", "", kicker.group(1))).strip() if kicker else "场景实战"
        summary = md_summary(htmllib.unescape(re.sub(r"<[^>]+>", "", lede.group(1)))) if lede else ""
        if len(summary) < 20:
            summary = md_summary(title_txt + "。WeaveFox Builder 场景文章，含可执行步骤与边界说明。")

        md = to_markdown(body.group(1))
        md = re.sub(r"^---\s*", "", md).strip()
        if re.search(r"^#\s+", md, flags=re.M):
            md = re.sub(r"^#\s+.*$", "", md, count=1).strip()

        date = dates.get(f"{BASE}/articles/{slug}/", FALLBACK_DATE)
        fm = (
            "---\n"
            f"title: {title_txt}\n"
            f"slug: {slug}\n"
            f"date: {date}\n"
            f"tag: {tag}\n"
            f"summary: {summary}\n"
            "draft: false\n"
            "---\n\n"
        )
        out.write_text(fm + md + "\n", encoding="utf-8")
        written.append((slug, date, len(md)))

    for slug, date, size in written:
        print(f"WRITE {slug} date={date} {size} chars")
    for s in skipped:
        print(f"SKIP  {s}（已存在）")
    for m in missing:
        print(f"FAIL  {m}")
    print(f"\n新增 {len(written)} 篇，跳过 {len(skipped)} 篇，失败 {len(missing)} 篇")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())