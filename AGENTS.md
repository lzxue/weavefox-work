# 给协作者与 AI Agent 的说明

这是 WeaveFox Builder 的引流 SEO 站点（线上：https://weavefox.work）。
你要做的是**写文章**，不是写页面。页面版式、SEO 元信息、首页卡片、sitemap 都由构建脚本生成。

## 你只需要动一个地方

在 `content/articles/` 下新建 `<slug>.md`，配图放 `content/articles/<slug>/images/`。
以 `_` 开头的文件（`_template.md`）是模板，不参与构建。

```bash
python3 scripts/new_article.py read-time --title "一个应用要读多久才不白做"
```

会生成骨架和配图目录。写完后把 frontmatter 里的 `draft` 改成 `false`。

## frontmatter 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `title` | 是 | 页面大标题，≤60 字 |
| `slug` | 是 | 地址标识，小写字母/数字/连字符，创建后不要改 |
| `date` | 是 | `YYYY-MM-DD`，决定文章排序 |
| `tag` | 是 | 卡片上的分类，≤14 字，如 `成本 · 上线` |
| `summary` | 是 | 40~120 字，用作首页卡片和 meta description |
| `seo_title` | 否 | 搜索标题，≤60 字；不填则 `title｜WeaveFox Builder` |
| `kicker` | 否 | 首屏小标签，默认用 `tag` |
| `lede` | 否 | 首屏导语，默认用 `summary` |
| `cover` | 否 | 分享图，默认 `/assets/xhs/cover.png` |
| `draft` | 否 | `true` 时跳过构建，不发布 |

## 正文规则

用标准 Markdown，再加两个本站指令块：

```markdown
:::stats
2000 | 积分 | 新用户注册
2000万 | token | 约合试错预算
:::

:::note
note / tip / warn 三种提示块
:::
```

图片写成 `![说明](images/step1.png "图注")`，文件放 `content/articles/<slug>/images/`。

硬性要求（构建会拦）：

- **不要写一级标题 `#`**，标题由模板生成；从 `##` 开始
- 不得承诺收益：不写「保证收益」「稳赚」「躺赚」「零风险」「月入过万」
- 链接一律 `https://`，下载页统一用 `https://www.weavefox.cn/builder`
- 图片必须真实存在，文件名不要带空格
- 金额、费率、积分换算要么引用官方口径，要么明确写「估算」

当前活动口径（以此为准）：新用户注册送 **2000 积分**、邀请双方各 **200**、每日签到 **100**、内置 DeepSeek。
出现「注册送 1000 积分」会被标记为过期口径。

## 命令

```bash
python3 scripts/check_articles.py   # 自检：字数、标题长度、禁用词、图片是否存在
python3 build.py                    # 构建到 dist/
bash scripts/publish.sh "说明" --yes  # 自检 + 构建 + 提交 + 推送到 main
```

`publish.sh` 不带 `--yes` 只做预览。**推送 main 等于对外发布**：GitHub Pages 和
https://weavefox.work 会同时更新。没有拿到明确的发布指令时，做完自检和构建就停，不要推送。

## 不要做的事

- 不要改 `dist/`，它是构建产物，改动会在下次构建被覆盖
- 不要手写新的 HTML 文章页；`src/articles/*.html` 是最早 4 篇的成品，视为锁定，保持原样
- 不要把凭证写进仓库；文章接口的 key 只在环境变量 `WEAVEFOX_API_KEY` 里
- 不要在文章里承诺收入、承诺审核通过、承诺排名

## 发到 WeaveFox 文章接口

站点发布之外，正文还可以同步到 WeaveFox 后台：

```bash
python3 scripts/publish_weavefox.py content/articles/foo.md --status draft --dry-run
python3 scripts/publish_weavefox.py content/articles/foo.md --status draft
```

默认只建草稿，确认无误后在后台转发布。接口会分配 slug，创建后不可改。