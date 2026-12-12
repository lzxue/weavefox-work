#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把「人群场景1000篇」转成两条发布通道的文章。

奇数序号 -> content/sets/crowd-cf/  （Cloudflare Pages，weavefox.work）
偶数序号 -> content/sets/crowd-wf/  （WeaveFox 文章接口，不进站点构建）

用法:
    python3 scripts/import_crowd_1000.py            # 预览统计，不写文件
    python3 scripts/import_crowd_1000.py --write    # 清理并重写两个目录

说明:
    - 源稿第一行是 H1，站点与 WeaveFox 都由外部生成标题，正文必须去掉。
    - 源稿第二行是给编辑器看的 HTML 注释元信息，发布时移除。
    - 配图已经是 AFTS 公网地址，站点与 WeaveFox 都能直接显示。
    - slug 固定为 crowd-<序号>，序号与源稿一一对应，重跑不改地址。
"""

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT.parent / "人群场景1000篇" / "成稿"
OUT_ROOT = ROOT / "content" / "sets"
TARGETS = {
    "cf": OUT_ROOT / "crowd-cf",
    "wf": OUT_ROOT / "crowd-wf",
}
DATE = "2026-12-12"

sys.path.insert(0, str(ROOT / "scripts"))
import article_spec  # noqa: E402

IMG_RE = re.compile(r"!\[[^\]]*\]\((https?://[^)\s]+)")


def image_url(body: str) -> str:
    m = IMG_RE.search(body)
    return m.group(1) if m else ""


def clean_body(raw: str) -> str:
    lines = raw.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    lines = [line for line in lines if not line.strip().startswith("<!--")]
    return "\n".join(lines).strip()


def make_summary(text: str) -> str:
    s = re.sub(r"\s+", " ", text).strip()
    if len(s) > 120:
        s = s[:118].rstrip("，。；、") + "。"
    if len(s) < 40:
        s = (s + "本文拆解这类场景的收款流程、验收项和边界。").strip()
    return s


def convert(item: dict) -> tuple[str, str]:
    src = SOURCE / item["file"]
    raw = src.read_text(encoding="utf-8")
    title = item["title"].strip()
    body = clean_body(raw)
    if not body.startswith("**WeaveFox Builder × AI 付**"):
        raise SystemExit("开头标语缺失：%s" % src.name)

    slug = "crowd-%03d" % int(item["seq"])
    summary = make_summary(item.get("excerpt") or body[:80])
    cover = image_url(body)
    meta = [
        "---",
        "title: %s" % title,
        "slug: %s" % slug,
        "date: %s" % DATE,
        "tag: %s" % item["angle"],
        "summary: %s" % summary,
        "seo_title: %s" % title,
        "kicker: 人群场景 · %s" % item["angle"],
        "lede: %s" % summary,
    ]
    if cover:
        meta.append("cover: %s" % cover)
    meta += ["draft: false", "---", ""]
    return "\n".join(meta) + body + "\n", slug


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=str(SOURCE))
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    source = Path(args.source)
    index_path = source / "index.json"
    if not index_path.exists():
        raise SystemExit("缺少索引：%s" % index_path)
    items = json.loads(index_path.read_text(encoding="utf-8"))["items"]
    if len(items) != 1000:
        raise SystemExit("源稿不是 1000 篇：%d" % len(items))

    buckets = {"cf": [], "wf": []}
    seen = set()
    problems = []
    for item in items:
        seq = int(item["seq"])
        bucket = "cf" if seq % 2 == 1 else "wf"
        text, slug = convert(item)
        meta, body = article_spec.parse(text)
        errors, _ = article_spec.check(meta, body, slug_dir=None)
        if errors:
            problems.append((item["file"], errors))
        if slug in seen:
            problems.append((item["file"], ["slug 重复：%s" % slug]))
        seen.add(slug)
        buckets[bucket].append((slug, text))

    print("奇数 -> Cloudflare：%d 篇" % len(buckets["cf"]))
    print("偶数 -> WeaveFox：%d 篇" % len(buckets["wf"]))
    if problems:
        for name, errors in problems[:10]:
            print("  FAIL %s：%s" % (name, "；".join(errors)))
        raise SystemExit("有 %d 篇未通过校验，未写入" % len(problems))

    if args.write:
        for key, folder in TARGETS.items():
            if folder.exists():
                shutil.rmtree(folder)
            folder.mkdir(parents=True, exist_ok=True)
            for slug, text in buckets[key]:
                (folder / (slug + ".md")).write_text(text, encoding="utf-8")
        print("written ->", OUT_ROOT)
    else:
        print("预览模式，未写文件；加 --write 落盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
