#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把五方向 1000 篇初稿转换成站点文章，并切成三个互斥部分。

用法:
    python3 scripts/import_1000.py --write
    python3 scripts/import_1000.py --source ../五方向选题库/成稿 --write

输出:
    content/sets/part1/  334 篇 -> GitHub Pages
    content/sets/part2/  333 篇 -> Cloudflare Pages
    content/sets/part3/  333 篇 -> WeaveFox 文章接口（不进入站点构建）

说明:
    - 源稿是一句话结构，第一行是 H1；站点由模板生成 H1，正文必须去掉。
    - slug 优先用 pypinyin 生成；没有安装时退回 wf-<方向>-<序号>，仍保证唯一。
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT.parent / "五方向选题库" / "成稿"
OUT_ROOT = ROOT / "content" / "sets"
DIRS = {
    "01": ("小程序", "支付宝小程序"),
    "02": ("跨端", "跨端应用"),
    "03": ("H5", "支付宝 H5"),
    "04": ("数据分析", "数据分析"),
    "05": ("地图", "地图可视化"),
}
PART_SIZES = (334, 333, 333)

try:
    from pypinyin import lazy_pinyin
except ImportError:  # 生成阶段没有依赖时仍能产出唯一 slug
    lazy_pinyin = None


def plain(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"^[>\s#*-]+", "", text)
    return re.sub(r"\s+", " ", text).strip()


def make_slug(direction: str, seq: int, obj: str) -> str:
    if lazy_pinyin:
        base = "".join(lazy_pinyin(obj))
        base = re.sub(r"[^a-z0-9]+", "", base.lower())
    else:
        base = ""
    suffix = f"wf-{direction}-{seq:03d}"
    return f"{suffix}-{base}" if base else suffix


def first_paragraph(lines):
    for line in lines:
        s = line.strip()
        if not s or s.startswith((">", "#", "!", "**", "---", ":::")):
            continue
        return plain(s)
    return ""


def summary_for(lines, title: str) -> str:
    text = first_paragraph(lines)
    if not text:
        text = plain(title)
    if len(text) > 120:
        text = text[:118].rstrip("，。；、") + "。"
    if len(text) < 40:
        text = (text + "本文拆解主流程、数据层、验收项和边界。").strip()
    return text


def convert(path: Path, direction: str, seq: int, series: str):
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    if not lines or not lines[0].startswith("# "):
        raise ValueError("缺少 H1：%s" % path)
    title = lines[0][2:].strip()
    body_lines = lines[1:]
    body_lines = [line for line in body_lines if not line.startswith("> 方向：")]
    body = "\n".join(body_lines).strip()
    body = body.replace("https://www.weavefox.cn/builder#downloads",
                        "https://www.weavefox.cn/builder")

    obj = path.stem.split("-", 2)[-1]
    slug = make_slug(direction, seq, obj)
    short, full = DIRS[direction]
    tag = series if len(series) <= 14 else series[:14]
    summary = summary_for(body_lines, title)
    kicker = f"{short} · {series}"
    meta = "\n".join([
        "---",
        f"title: {title}",
        f"slug: {slug}",
        "date: 2026-12-11",
        f"tag: {tag}",
        f"summary: {summary}",
        f"seo_title: {title}",
        f"kicker: {kicker}",
        f"lede: {summary}",
        "draft: false",
        "---",
        "",
    ])
    return f"{meta}\n{body}\n", slug


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=str(DEFAULT_SOURCE))
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    source = Path(args.source)
    if not source.exists():
        raise SystemExit("源目录不存在：%s" % source)

    src_files = []
    for d in ("01", "02", "03", "04", "05"):
        folder = source / d
        if not folder.exists():
            raise SystemExit("缺少方向目录：%s" % folder)
        src_files.extend(sorted(folder.glob("*.md")))
    if len(src_files) != 1000:
        raise SystemExit("源稿数量不是 1000：%d" % len(src_files))

    bounds = []
    start = 0
    for size in PART_SIZES:
        bounds.append((start, start + size))
        start += size

    if args.write:
        for part in (1, 2, 3):
            out = OUT_ROOT / f"part{part}"
            if out.exists():
                shutil.rmtree(out)
            out.mkdir(parents=True, exist_ok=True)

    counts = {1: 0, 2: 0, 3: 0}
    seen = set()
    for i, path in enumerate(src_files):
        direction = path.parent.name
        seq = i + 1
        series = ""
        raw = path.read_text(encoding="utf-8")
        m = re.search(r"系列：(.+?)\s+选题序号", raw)
        if m:
            series = m.group(1).strip()
        text, slug = convert(path, direction, seq, series)
        if slug in seen:
            raise SystemExit("slug 重复：%s" % slug)
        seen.add(slug)

        part = 1 if i < bounds[0][1] else 2 if i < bounds[1][1] else 3
        counts[part] += 1
        if args.write:
            (OUT_ROOT / f"part{part}" / f"{slug}.md").write_text(text, encoding="utf-8")

    print("part1=%d part2=%d part3=%d total=%d" %
          (counts[1], counts[2], counts[3], sum(counts.values())))
    if args.write:
        print("written ->", OUT_ROOT)


if __name__ == "__main__":
    sys.exit(main())
