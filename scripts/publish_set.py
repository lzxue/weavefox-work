#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量把一套 Markdown 文章发到 WeaveFox 文章接口，并用 manifest 去重。

背景：创建接口不接收 slug，slug 由服务端生成且创建后不可改，重复 POST 会产生
重复文章。所以这里做两层保护：

1. 本地 manifest：每成功一篇就落盘，重跑直接跳过；
2. 远端标题比对：先分页拉取线上全部标题，已存在的标题不再提交。

用法:
    # 先看会发什么，不发请求
    python3 scripts/publish_set.py --dir content/sets/part3 --dry-run

    # 正式发布，默认 status=published
    python3 scripts/publish_set.py --dir content/sets/part3

    # 只发前 3 篇验证
    python3 scripts/publish_set.py --dir content/sets/part3 --limit 3

凭证：环境变量 WEAVEFOX_API_KEY；没有时读 --env-file（默认仓库上一级的 .env）。
只解析 WEAVEFOX_API_KEY 这一行，不加载其它变量。
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import article_spec  # noqa: E402

API = "https://prepub.weavefox.cn/api/admin/open/v1/articles"


def read_key(explicit: str = "") -> str:
    key = os.environ.get("WEAVEFOX_API_KEY", "").strip()
    if key:
        return key

    candidates = [Path(explicit)] if explicit else [
        ROOT.parent / ".env",
        ROOT / ".env",
        ROOT / ".weavefox.env",
    ]
    for path in candidates:
        if not path or not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("WEAVEFOX_API_KEY="):
                raw = line.split("=", 1)[1].strip()
                return raw.split(";")[0].split(",")[-1].strip()
    raise SystemExit("缺少 WEAVEFOX_API_KEY：设置环境变量或用 --env-file 指定文件")


def request_json(url: str, key: str, payload=None, timeout: int = 60):
    data = None
    headers = {"x-api-key": key}
    method = "GET"
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def remote_index(key: str, page_size: int = 100) -> dict:
    """返回 {title: slug}，用于跳过线上已有文章。"""
    titles = {}
    page = 1
    while True:
        url = f"{API}?page={page}&pageSize={page_size}"
        data = request_json(url, key)
        if data.get("code") != 0:
            raise SystemExit("拉取线上文章列表失败：%s" %
                             json.dumps(data, ensure_ascii=False)[:300])
        body = data.get("data") or {}
        items = body.get("list") or []
        for item in items:
            title = str(item.get("title") or "").strip()
            if title:
                titles[title] = str(item.get("slug") or "")
        total = int(body.get("total") or 0)
        if not items or page * page_size >= total:
            break
        page += 1
    return titles


def load_manifest(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raise SystemExit("manifest 不是合法 JSON：%s" % path)
    return {"api": API, "items": {}}


def save_manifest(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(path)


def publish(path: Path, key: str, status: str, attempts: int = 3):
    meta, body = article_spec.parse(path.read_text(encoding="utf-8"))
    errors, _ = article_spec.check(meta, body,
                                   slug_dir=path.parent / str(meta.get("slug") or ""))
    if errors:
        raise ValueError("校验未通过：" + "；".join(errors))

    payload = {
        "title": str(meta["title"]),
        "summary": str(meta["summary"]),
        "content": body.strip(),
        "status": status,
    }
    last = ""
    for i in range(attempts):
        try:
            data = request_json(API, key, payload)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            last = "HTTP %s %s" % (exc.code, detail)
            if 400 <= exc.code < 500:
                break
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = "网络错误 %s" % exc
        else:
            if data.get("code") == 0:
                return str((data.get("data") or {}).get("slug") or "")
            last = "接口拒绝 %s" % json.dumps(data, ensure_ascii=False)[:300]
        time.sleep(2 * (i + 1))
    raise RuntimeError(last)


def main():
    ap = argparse.ArgumentParser(description="批量发布一套文章到 WeaveFox")
    ap.add_argument("--dir", default="content/sets/part3", help="文章目录")
    ap.add_argument("--manifest", default="", help="默认 <dir>-published.json")
    ap.add_argument("--status", choices=("draft", "published"), default="published")
    ap.add_argument("--limit", type=int, default=0, help="本次最多发几篇，0 表示全部")
    ap.add_argument("--dry-run", action="store_true", help="只列计划，不发请求")
    ap.add_argument("--env-file", default="", help="读取 WEAVEFOX_API_KEY 的文件")
    ap.add_argument("--remote-check", action="store_true", default=True,
                    help="发布前拉取线上标题去重（默认开启）")
    ap.add_argument("--no-remote-check", dest="remote_check", action="store_false")
    ap.add_argument("--interval", type=float, default=0.3, help="每篇之间的间隔秒数")
    args = ap.parse_args()

    folder = (ROOT / args.dir).resolve() if not Path(args.dir).is_absolute() else Path(args.dir)
    files = sorted(folder.glob("*.md"))
    if not files:
        raise SystemExit("目录里没有 Markdown：%s" % folder)

    manifest_path = Path(args.manifest) if args.manifest else folder.parent / (folder.name + "-published.json")
    manifest = load_manifest(manifest_path)
    done = manifest.setdefault("items", {})

    pending = [p for p in files if p.stem not in done]
    print("目录 %s：共 %d 篇，manifest 已完成 %d 篇，待发 %d 篇" %
          (folder.name, len(files), len(files) - len(pending), len(pending)))

    if args.dry_run:
        for p in pending[:args.limit or len(pending)]:
            meta, _ = article_spec.parse(p.read_text(encoding="utf-8"))
            print("  %s → %s" % (p.name, meta["title"]))
        print("dry-run，未发送")
        return 0

    key = read_key(args.env_file)

    titles = {}
    if args.remote_check:
        titles = remote_index(key)
        print("线上已有标题 %d 个" % len(titles))

    limit = args.limit or len(pending)
    sent = skipped = 0
    failures = []
    for path in pending[:limit]:
        meta, _ = article_spec.parse(path.read_text(encoding="utf-8"))
        title = str(meta["title"]).strip()
        if title in titles:
            done[path.stem] = {
                "title": title,
                "remote_slug": titles[title],
                "status": "skipped",
                "reason": "线上已存在同标题",
            }
            save_manifest(manifest_path, manifest)
            skipped += 1
            print("  skip %s（线上已有 %s）" % (path.name, titles[title]))
            continue
        try:
            slug = publish(path, key, args.status)
        except (RuntimeError, ValueError) as exc:
            failures.append({"file": path.name, "error": str(exc)})
            print("  FAIL %s：%s" % (path.name, exc))
            continue
        done[path.stem] = {
            "title": title,
            "remote_slug": slug,
            "status": args.status,
            "published_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        titles[title] = slug
        save_manifest(manifest_path, manifest)
        sent += 1
        print("  ok   %s -> %s" % (path.name, slug))
        if args.interval:
            time.sleep(args.interval)

    print("完成：发送 %d，跳过 %d，失败 %d；manifest：%s" %
          (sent, skipped, len(failures), manifest_path))
    if failures:
        print(json.dumps(failures, ensure_ascii=False, indent=2))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
