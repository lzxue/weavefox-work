#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把本地 Markdown 正文同步到已发布的 WeaveFox 文章。

只更新正文（PATCH /articles/<slug>），不动标题、摘要和状态；slug 从
`content/sets/partN-published.json` 读取，避免依赖服务端重新分配。

用法:
    # 先看会改哪些文章，不发请求
    python3 scripts/patch_weavefox_bodies.py --dir content/sets/part3 --dry-run

    # 正式同步，只改正文含头图的文章
    python3 scripts/patch_weavefox_bodies.py --dir content/sets/part3
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import article_spec  # noqa: E402

API = "https://prepub.weavefox.cn/api/admin/open/v1/articles/%s"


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
        if path and path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("WEAVEFOX_API_KEY="):
                    raw = line.split("=", 1)[1].strip()
                    return raw.split(";")[0].split(",")[-1].strip()
    raise SystemExit("缺少 WEAVEFOX_API_KEY：设置环境变量或用 --env-file 指定文件")


def load_slugs(folder: Path) -> dict:
    manifest = folder.parent / (folder.name + "-published.json")
    if not manifest.exists():
        raise SystemExit("缺少发布清单：%s" % manifest)
    data = json.loads(manifest.read_text(encoding="utf-8"))
    out = {}
    for stem, item in (data.get("items") or {}).items():
        slug = str(item.get("remote_slug") or "").strip()
        if slug:
            out[stem] = slug
    return out


def main():
    ap = argparse.ArgumentParser(description="同步已发布文章的正文")
    ap.add_argument("--dir", default="content/sets/part3")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sleep", type=float, default=1.0)
    ap.add_argument("--env-file", default="")
    args = ap.parse_args()

    folder = (ROOT / args.dir).resolve() if not Path(args.dir).is_absolute() else Path(args.dir)
    files = sorted(folder.glob("*.md"))
    slugs = load_slugs(folder)

    targets = []
    missing = []
    for path in files:
        slug = slugs.get(path.stem)
        if not slug:
            missing.append(path.name)
            continue
        meta, body = article_spec.parse(path.read_text(encoding="utf-8"))
        errors, _ = article_spec.check(meta, body)
        if errors:
            print("SKIP(校验失败) %s：%s" % (path.name, "；".join(errors)))
            continue
        targets.append((path, slug, body.strip()))

    print("目录 %s：共 %d 篇，可同步 %d 篇，缺 slug %d 篇" %
          (folder.name, len(files), len(targets), len(missing)))

    if args.dry_run:
        for path, slug, body in targets[: args.limit or len(targets)]:
            has_cover = "/assets/covers/" in body
            print("  %s -> %s cover=%s" % (path.name, slug, "yes" if has_cover else "no"))
        print("dry-run，未发送")
        return 0

    key = read_key(args.env_file)
    ok = fail = 0
    failures = []
    for idx, (path, slug, body) in enumerate(targets[: args.limit or len(targets)], 1):
        req = urllib.request.Request(
            API % slug,
            data=json.dumps({"content": body}, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-api-key": key},
            method="PATCH",
        )
        detail = ""
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if data.get("code") == 0:
                ok += 1
                print("[%d/%d] OK %s" % (idx, len(targets), slug))
            else:
                fail += 1
                detail = json.dumps(data, ensure_ascii=False)[:200]
                print("[%d/%d] REJECT %s %s" % (idx, len(targets), slug, detail))
        except urllib.error.HTTPError as exc:
            fail += 1
            detail = "%s %s" % (exc.code, exc.read().decode("utf-8", "replace")[:200])
            print("[%d/%d] HTTPERR %s %s" % (idx, len(targets), slug, detail))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            fail += 1
            detail = "net %s" % exc
            print("[%d/%d] NETERR %s %s" % (idx, len(targets), slug, detail))

        if detail:
            failures.append({"slug": slug, "error": detail})
        if idx < len(targets) and args.sleep:
            time.sleep(args.sleep)

    print("SUMMARY ok=%d fail=%d total=%d" % (ok, fail, len(targets)))
    if failures:
        print(json.dumps(failures[:5], ensure_ascii=False, indent=2))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
