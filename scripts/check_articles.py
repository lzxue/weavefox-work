#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""文章自检：在提交前发现会被构建拦下或影响 SEO 的问题。

用法:
    python3 scripts/check_articles.py            # 有 error 时退出码 1
    python3 scripts/check_articles.py --strict   # warning 也算失败
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import article_spec  # noqa: E402

MD_DIR = ROOT / "content" / "articles"

# 与 build.py 的 LEGACY_ARTICLES 保持一致：这些 slug 已被手写文章占用
RESERVED = {"one-person-company", "zero-threshold", "credits-budget", "xhs-tool"}


def main():
    ap = argparse.ArgumentParser(description="文章自检")
    ap.add_argument("--strict", action="store_true", help="warning 也按失败处理")
    args = ap.parse_args()

    files = sorted(p for p in MD_DIR.glob("*.md") if not p.name.startswith("_"))
    if not files:
        print("content/articles/ 下还没有文章")
        return 0

    total_err = total_warn = 0
    for path in files:
        try:
            meta, body = article_spec.parse(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            print("[FAIL] %s\n  - %s" % (path.name, exc))
            total_err += 1
            continue

        errors, warnings = article_spec.check(
            meta, body, slug_dir=path.parent / str(meta.get("slug") or ""), known_slugs=RESERVED
        )
        draft = "（草稿）" if meta.get("draft") is True else ""
        words = len(article_spec.body_text(body))

        if errors or warnings:
            head = "FAIL" if errors else "WARN"
            print("[%s] %s%s  %s 字" % (head, path.name, draft, words))
            for e in errors:
                print("  ✗ %s" % e)
            for w in warnings:
                print("  ! %s" % w)
        else:
            print("[ OK ] %s%s  %s 字" % (path.name, draft, words))

        total_err += len(errors)
        total_warn += len(warnings)

    print("\n共 %d 篇：%d 个错误，%d 个提醒" % (len(files), total_err, total_warn))
    if total_err or (args.strict and total_warn):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())