# weavefox-work

WeaveFox Builder 的引流 SEO 站点，线上地址计划为 **https://weavefox.work**。

首页负责承接搜索流量并导向下载页（`https://www.weavefox.cn/builder`），文章区收录 4 篇实战文章。

## 结构

```
content/articles/          ← 新文章写在这里（Markdown，见 AGENTS.md）
  _template.md             模板，不参与构建
  <slug>/images/           该文章的配图
src/
  chrome.css               全站共享：顶部导航、页脚
  landing.css              首页 / 列表页 / 404 样式
  article.css              Markdown 文章页样式
  assets/xhs/              手写文章的配图
  assets/covers/           五方向成稿的方向头图（25 张，1600×680）
  articles/*.html          最早 4 篇手写文章（锁定，保持原样）
scripts/
  mdrender.py              Markdown → HTML（零依赖）
  article_spec.py          frontmatter 契约与校验规则
  new_article.py           生成文章骨架
  check_articles.py        文章自检
  publish_weavefox.py      发布到 WeaveFox 文章接口
  publish_set.py           批量发布一套文章（创建，按标题去重）
  patch_weavefox_bodies.py 更新已发布文章的正文（PATCH）
  publish.sh               自检 + 构建 + 提交 + 推送
build.py                   构建脚本：src/ + content/ -> dist/
dist/                      构建产物（不提交）
```

## 两种文章来源

- **Markdown（推荐给 agent）**：`content/articles/<slug>.md`，构建时套模板生成页面
- **手写 HTML**：`src/articles/*.html`，最早 4 篇，结构特殊，保持不变

两者在首页、文章列表和 sitemap 里是同一份数据源，按 `date` 倒序排列，
`pin: True` 的文章置顶。新增文章只需放 Markdown，不用改 `build.py`。

## 本地构建

```bash
python3 build.py
```

产物在 `dist/`，无第三方依赖，只用 Python 标准库。

预览注意事项：直接用内置预览打开 `dist/index.html` 后再点链接进入文章；如果直接打开
`dist/articles/<slug>/index.html`，服务器会把该文件所在目录当成站点根，`../../assets/`
会解析失败。这是预览方式的限制，不是站点问题。

## 五方向成稿与头图

`content/sets/part1..3` 由 `../五方向选题库/成稿` 导入，三部分分别发到 GitHub Pages、
Cloudflare 和 WeaveFox 后台。每篇正文顶部有一张方向头图，图片放在 `src/assets/covers/`，
构建时复制到 `assets/covers/`：

- 站点文章：`cover` 用根路径 `/assets/covers/cover-*.png`，用于卡片、og:image 和 JSON-LD
- 正文图片：part1 用 `https://weavefox.site/...`，part2/part3 用 `https://weavefox.work/...`，
  这样 WeaveFox 后台的文章也能直接显示
- 重新导入：`python3 scripts/import_1000.py --write`，会沿用已有 slug，不改文章地址
- 同步 part3 正文：`python3 scripts/patch_weavefox_bodies.py --dir content/sets/part3`

## 部署

推送到 `main` 分支后，GitHub Actions 一次构建、双端发布：

| 目标 | 地址 | 说明 |
|---|---|---|
| GitHub Pages | `https://lzxue.github.io/weavefox-work/` | 源码仓预览，全站相对路径，子路径可用 |
| Cloudflare Pages | `https://weavefox.work` / `https://www.weavefox.work` | 主域名，项目 `weavefox-builder-12` |

工作流在 `.github/workflows/pages.yml`，两个部署任务共用同一次 `python3 build.py` 产物。
Cloudflare 那一步通过仓库 Secrets 里的 `CLOUDFLARE_API_TOKEN`、`CLOUDFLARE_ACCOUNT_ID`
调用 `wrangler pages deploy`。换账号或换项目名时，改工作流里的 `--project-name` 并更新 Secret。

`dist/_redirects` 负责旧地址跳转（`/01-one-person-company` → `/articles/one-person-company/`），
Cloudflare Pages 会自动读取；GitHub Pages 不支持该文件，访问旧路径会 404。

## 环境变量

模板在 `.env.example`，复制成 `.env` 后填值（`.env` 已在 `.gitignore`，不会入库）：

```bash
cp .env.example .env && chmod 600 .env
set -a; . ./.env; set +a      # 每行必须是注释或 KEY=VALUE，否则这里会报错
```

| 变量 | 谁用 | 需要同步到 GitHub Secrets |
|---|---|---|
| `WEAVEFOX_API_KEY` | `scripts/publish_weavefox.py`（本地发文章） | 否，目前不进 CI |
| `CLOUDFLARE_ACCOUNT_ID` | 本地 `wrangler` 手动部署 | 是，工作流已引用 |
| `CLOUDFLARE_API_TOKEN` | 本地 `wrangler` 手动部署 | 是，工作流已引用 |
| `OSS_*` | 预留，脚本尚未接入 | 否 |
| `GH_TOKEN` | 可选，替代 `gh auth login` | 否 |

CI 读的是仓库 Secrets，不是仓库里的 `.env`：Settings → Secrets and variables → Actions。
两者同名，方便对照；改本地值不会自动改线上，反之亦然。

## 域名与 DNS

`weavefox.work` 与 `www.weavefox.work` 已绑定到 Cloudflare Pages 项目 `weavefox-builder-12`：

- 阿里云云解析：`@` 与 `www` 各一条 CNAME，指向 `weavefox-builder-12.pages.dev`
- 证书由 Cloudflare 自动签发（Google Trust Services）

注意：`@` 用了 CNAME，将来要配企业邮箱（MX 记录）会冲突，届时需改用 Cloudflare 托管 DNS
或采用邮箱服务商提供的其它验证方式。

若要改回 GitHub Pages 托管主域名，需把 `@` 换成 4 条 A 记录
（`185.199.108.153` / `185.199.109.153` / `185.199.110.153` / `185.199.111.153`），
`www` 指向 `lzxue.github.io`，并在 Cloudflare Pages 里移除两个自定义域名，
同时在仓库 `Settings → Pages → Custom domain` 填 `weavefox.work`。

两个域名目前返回相同内容，搜索引擎可能视为重复页面；页面里的 `canonical` 统一指向
`https://weavefox.work`，如需彻底消除，可在 Cloudflare 加一条 Redirect Rule 把 `www` 301 到 apex。

## SEO 已做的部分

- 每页独立 `title` / `description` / `canonical` / OG / Twitter Card
- JSON-LD：首页 `WebSite` + `FAQPage` + `ItemList`，文章页 `Article` + `BreadcrumbList`
- `sitemap.xml`、`robots.txt`、404 页面
- 语义化标题层级、FAQ 折叠块、内链（首页 ↔ 文章 ↔ 下载页）
- 下载链接带 UTM：`utm_source=weavefox.work`，便于看来自站点的转化

## 内容维护

**新增文章（推荐，给 agent 用）**

```bash
python3 scripts/new_article.py read-time --title "标题"
# 写正文，配图放 content/articles/read-time/images/
python3 scripts/check_articles.py     # 自检
python3 build.py                      # 构建
bash scripts/publish.sh "content: 新增 read-time" --yes
```

frontmatter 字段、可用语法和硬性规则见 `AGENTS.md`。

**改手写文章**

编辑 `src/articles/*.html`，同步更新 `build.py` 里 `LEGACY_ARTICLES` 的标题、摘要、日期。

## 发布前需确认的口径

1. **2000 积分**：正文按 12 月活动口径写。官网首页若仍显示 1000，上线前需统一。
2. **DeepSeek 表述**：站点写的是「内置 DeepSeek 模型，注册即可使用」。如果模型调用实际扣积分，
   建议改为「内置 DeepSeek 模型，用积分即可调用」。
3. **平台数据**：首页原先的「1.5 万+ 应用 / 400+ 接入支付宝 AI 付 / 1000+ 付费用户」已按要求移除，
   文章与首页都不再出现这组数字；后续要恢复需重新核对口径。
4. **费率**：Vibe Pay 综合费率约 1.0%~1.4%，以官方最新公示为准。
5. 全站不承诺收益。