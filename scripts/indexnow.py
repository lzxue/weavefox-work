#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把站点 URL 提交到 IndexNow（Bing / Yandex 等）。

IndexNow 要求站点根目录存在 <key>.txt，内容与提交的 key 一致。
build.py 会在 dist 里生成该文件；部署完成后运行本脚本即可。

用法:
    python3 scripts/indexnow.py                          # 提交 sitemap 里的全部 URL
    python3 scripts/indexnow.py --dry-run                # 只看要提交什么
    python3 scripts/indexnow.py --key-file dist/<key>.txt
    python3 scripts/indexnow.py --endpoint https://www.bing.com/indexnow

退出码:
    0  已提交（或 dry-run）
    1  提交失败，或线上还没有 key 文件
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_HOST = "weavefox.work"
DEFAULT_SITEMAP = "https://weavefox.work/sitemap.xml"
KEY_LOCATION = "https://weavefox.work/{key}.txt"
UA = "weavefox-indexnow/1.0 (+https://weavefox.work/)"
SITEMAP_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")


def fetch(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def sitemap_urls(sitemap: str) -> list:
    """sitemap 参数可以是线上 URL，也可以是本地文件。

    默认优先用 dist/sitemap.xml：刚部署完线上可能还是 CDN 缓存的旧版本，
    直接读本次构建产物才能保证提交的是这次新增的 URL。
    """
    if sitemap.startswith("http://") or sitemap.startswith("https://"):
        return SITEMAP_RE.findall(fetch(sitemap))
    return SITEMAP_RE.findall(Path(sitemap).read_text(encoding="utf-8"))


def default_sitemap(dist: str = "dist") -> str:
    local = Path(dist) / "sitemap.xml"
    return str(local) if local.exists() else DEFAULT_SITEMAP


def find_key(key_file: str, dist: str = "dist") -> str:
    if key_file:
        return Path(key_file).read_text(encoding="utf-8").strip()
    # 默认从构建目录里找 <32位十六进制>.txt，取第一个
    for p in sorted(Path(dist).glob("*.txt")):
        body = p.read_text(encoding="utf-8").strip()
        if re.fullmatch(r"[0-9a-fA-F]{8,128}", body):
            return body
    raise SystemExit("找不到 IndexNow key：dist 里没有 <key>.txt，先跑 build.py")


def verify_key(key: str) -> None:
    """提交前确认线上能取到 key 文件；取不到时 IndexNow 会拒绝。"""
    url = KEY_LOCATION.format(key=key)
    try:
        body = fetch(url).strip()
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"线上 key 文件不可用：{url} 返回 {exc.code}")
    except urllib.error.URLError as exc:
        raise SystemExit(f"线上 key 文件不可用：{url}（{exc.reason}）")
    if body != key:
        raise SystemExit(f"线上 key 文件内容不匹配：{url}")


def submit(host: str, key: str, urls: list, endpoint: str) -> int:
    payload = {
        "host": host,
        "key": key,
        "keyLocation": KEY_LOCATION.format(key=key),
        "urlList": urls,
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"IndexNow {resp.status}：已提交 {len(urls)} 条 URL")
            return 0
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        print(f"IndexNow 失败：HTTP {exc.code} {detail}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"IndexNow 失败：{exc.reason}", file=sys.stderr)
        return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="提交 sitemap URL 到 IndexNow")
    ap.add_argument("--sitemap", default="",
                    help="默认读 <dist>/sitemap.xml；也可传线上 URL")
    ap.add_argument("--dist", default="dist", help="构建产物目录，默认 dist/")
    ap.add_argument("--host", default=DEFAULT_HOST)
    ap.add_argument("--key-file", default="")
    ap.add_argument("--endpoint", default="https://api.indexnow.org/indexnow")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    sitemap = args.sitemap or default_sitemap(args.dist)
    key = find_key(args.key_file, args.dist)
    urls = sitemap_urls(sitemap)
    if not urls:
        print("sitemap 里没有 URL", file=sys.stderr)
        return 1

    print(f"key: {key}")
    print(f"sitemap: {sitemap}（{len(urls)} 条）")
    if args.dry_run:
        for u in urls:
            print("  ", u)
        return 0

    verify_key(key)
    return submit(args.host, key, urls, args.endpoint)


if __name__ == "__main__":
    sys.exit(main())