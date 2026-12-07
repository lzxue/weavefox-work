#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Markdown 文章发到 WeaveFox 文章接口。

接口契约（沿用现有后台开放接口）：
    POST https://prepub.weavefox.cn/api/admin/open/v1/articles
    header: x-api-key
    body:   {"title", "summary", "content", "status"}
    status: draft | published
    正文为 Markdown，不写一级标题；slug 由服务端生成，创建后不可改

用法:
    python3 scripts/publish_weavefox.py content/articles/foo.md --status draft
    python3 scripts/publish_weavefox.py content/articles/foo.md --status draft --dry-run

凭证：环境变量 WEAVEFOX_API_KEY（可放在仓库外的 .env 里再 source）
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import article_spec  # noqa: E402

API = "https://prepub.weavefox.cn/api/admin/open/v1/articles"


def main():
    ap = argparse.ArgumentParser(description="发布文章到 WeaveFox")
    ap.add_argument("file", help="Markdown 文件路径")
    ap.add_argument("--status", choices=("draft", "published"), default="draft")
    ap.add_argument("--dry-run", action="store_true", help="只打印请求，不发出去")
    args = ap.parse_args()

    path = Path(args.file)
    meta, body = article_spec.parse(path.read_text(encoding="utf-8"))

    errors, _ = article_spec.check(meta, body, slug_dir=path.parent / str(meta.get("slug") or ""))
    if errors:
        raise SystemExit("校验未通过，先修：\n  - " + "\n  - ".join(errors))

    payload = {
        "title": str(meta["title"]),
        "summary": str(meta["summary"]),
        "content": body.strip(),
        "status": args.status,
    }

    if args.dry_run:
        print("POST %s" % API)
        print("x-api-key: <%s>" % ("已设置" if os.environ.get("WEAVEFOX_API_KEY") else "未设置"))
        print(json.dumps(payload, ensure_ascii=False, indent=2)[:1200])
        return 0

    key = os.environ.get("WEAVEFOX_API_KEY")
    if not key:
        raise SystemExit("缺少环境变量 WEAVEFOX_API_KEY")

    req = urllib.request.Request(
        API,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-api-key": key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise SystemExit("接口返回 %s：%s" % (exc.code, detail))
    except urllib.error.URLError as exc:
        raise SystemExit("网络错误：%s" % exc)

    if data.get("code") != 0:
        raise SystemExit("接口拒绝：%s" % json.dumps(data, ensure_ascii=False)[:500])

    slug = (data.get("data") or {}).get("slug", "")
    print("已创建（%s）：https://prepub.weavefox.cn/articles/%s" % (args.status, slug))
    return 0


if __name__ == "__main__":
    sys.exit(main())