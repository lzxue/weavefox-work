#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新建一篇 Markdown 文章骨架。

用法:
    python3 scripts/new_article.py read-time --title "一个应用要读多久才不白做"
"""

import argparse
import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD_DIR = ROOT / "content" / "articles"

SKELETON = """---
title: {title}
slug: {slug}
date: {date}
tag: {tag}
summary: 用 40~120 字说清这篇写给谁、解决什么问题，会用在首页卡片和搜索描述里。
cover: /assets/xhs/cover.png
draft: true
---

## 一、开头先给结论

把结论放在第一段，不要铺垫。读者决定要不要继续看，只有这一段的时间。

## 二、展开

:::stats
2000 | 积分 | 新用户注册
2000万 | token | 约合试错预算
:::

中间用二级标题分段，每段只讲一件事。

## 三、可执行的做法

1. 第一步
2. 第二步
3. 第三步

## 四、收尾

不要写收益承诺。想让读者动手，就指到下载页。
"""


def main():
    ap = argparse.ArgumentParser(description="新建文章骨架")
    ap.add_argument("slug", help="文章地址标识，小写字母、数字和连字符")
    ap.add_argument("--title", default="待填写：一句话标题", help="文章标题")
    ap.add_argument("--tag", default="实战 · 方法", help="分类标签")
    args = ap.parse_args()

    path = MD_DIR / ("%s.md" % args.slug)
    if path.exists():
        raise SystemExit("已存在：%s" % path)

    MD_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(
        SKELETON.format(
            title=args.title,
            slug=args.slug,
            date=dt.date.today().isoformat(),
            tag=args.tag,
        ),
        encoding="utf-8",
    )
    (MD_DIR / args.slug / "images").mkdir(parents=True, exist_ok=True)

    print("已创建：%s" % path.relative_to(ROOT))
    print("配图目录：%s" % (MD_DIR / args.slug / "images").relative_to(ROOT))
    print("下一步：写完正文后把 draft 改成 false，再跑 python3 scripts/check_articles.py")


if __name__ == "__main__":
    main()