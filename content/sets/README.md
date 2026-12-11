# content/sets：新增 1000 篇的三平台互斥拆分

由 `scripts/import_1000.py` 从 `../五方向选题库/成稿` 转换生成，源稿顺序为
`01`→`05`、每个方向 `001`→`200`。

| 目录 | 篇数 | 去向 | 构建命令 |
|---|---:|---|---|
| `part1/` | 334 | GitHub Pages（weavefox.site） | `python3 build.py --part 1 --out dist-gh` |
| `part2/` | 333 | Cloudflare Pages（weavefox.work） | `python3 build.py --part 2 --out dist-cf` |
| `part3/` | 333 | WeaveFox 文章接口（不进站点构建） | `python3 scripts/publish_set.py --dir content/sets/part3` |

三套 slug 互不重复；`content/articles/` 里的历史文章按既有安排同时保留在两个站点。

## 重新生成

```bash
python3 scripts/import_1000.py --write
```

脚本会先清空 `part1..3` 再写入，源稿改动后重跑即可；它只重写这三个目录，不动 `content/articles/`。
没有安装 `pypinyin` 时 slug 退回 `wf-<方向>-<序号>`，仍然唯一。

## 发布 part3

`scripts/publish_set.py` 每成功一篇就把远程 slug 写进 `part3-published.json`，
重跑会跳过已完成、并按线上标题再查一次，避免接口不接收 slug 造成的重复文章。
先 `--limit 1` 验证，再跑全量。
