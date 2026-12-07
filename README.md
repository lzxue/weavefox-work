# weavefox-work

WeaveFox Builder 的引流 SEO 站点，线上地址计划为 **https://weavefox.work**。

首页负责承接搜索流量并导向下载页（`https://www.weavefox.cn/builder`），文章区收录 4 篇实战文章。

## 结构

```
src/
  chrome.css             全站共享：顶部导航、页脚
  landing.css            首页 / 列表页 / 404 样式
  assets/xhs/            文章配图（7 张官方界面截图，1400px 宽）
  articles/*.html        4 篇文章源文件（自包含样式）
build.py                 构建脚本：src/ -> dist/
dist/                    构建产物（不提交）
.github/workflows/       GitHub Pages 部署
```

## 本地构建

```bash
python3 build.py
```

产物在 `dist/`，无第三方依赖，只用 Python 标准库。

预览注意事项：直接用内置预览打开 `dist/index.html` 后再点链接进入文章；如果直接打开
`dist/articles/<slug>/index.html`，服务器会把该文件所在目录当成站点根，`../../assets/`
会解析失败。这是预览方式的限制，不是站点问题。

## 部署

推送到 `main` 分支后，GitHub Actions 自动构建并发布到 Pages：

```
Settings → Pages → Build and deployment → Source: GitHub Actions
```

首次启用后，站点会出现在 `https://<用户名>.github.io/weavefox-work/`。
站内所有链接都用相对路径，因此既能跑在子路径，也能跑在自定义域名根目录。

## 绑定 weavefox.work

两种方式，二选一：

**A. 继续用 Cloudflare Pages（现状）**
把 `dist/` 的内容同步到 Cloudflare Pages 项目即可，GitHub 只作为源码仓库。

**B. 改用 GitHub Pages**
1. 在仓库 `Settings → Pages → Custom domain` 填 `weavefox.work`，勾选 Enforce HTTPS
2. 在阿里云云解析改记录：
   - 主机记录 `@`，类型 A，值 `185.199.108.153` / `185.199.109.153` / `185.199.110.153` / `185.199.111.153`
   - 主机记录 `www`，类型 CNAME，值 `<用户名>.github.io`
3. 同时到 Cloudflare Pages 项目里移除 `weavefox.work` 与 `www.weavefox.work` 两个自定义域名，避免两边同时声明同一域名

## SEO 已做的部分

- 每页独立 `title` / `description` / `canonical` / OG / Twitter Card
- JSON-LD：首页 `WebSite` + `FAQPage` + `ItemList`，文章页 `Article` + `BreadcrumbList`
- `sitemap.xml`、`robots.txt`、404 页面
- 语义化标题层级、FAQ 折叠块、内链（首页 ↔ 文章 ↔ 下载页）
- 下载链接带 UTM：`utm_source=weavefox.work`，便于看来自站点的转化

## 内容维护

改文章：编辑 `src/articles/*.html`，同步更新 `build.py` 里 `ARTICLES` 的标题、摘要、日期。
加文章：在 `src/articles/` 放文件，在 `ARTICLES` 里加一条，重新构建即可，sitemap 会自动生成。

## 发布前需确认的口径

1. **2000 积分**：正文按 12 月活动口径写。官网首页若仍显示 1000，上线前需统一。
2. **DeepSeek 表述**：站点写的是「内置 DeepSeek 模型，注册即可使用」。如果模型调用实际扣积分，
   建议改为「内置 DeepSeek 模型，用积分即可调用」。
3. **数据来源**：1.5 万+ 应用、400+ 接入支付宝 AI 付、1000+ 付费用户来自官方公开数据，
   页面已标注「不代表单个应用的表现」。
4. **费率**：Vibe Pay 综合费率约 1.0%~1.4%，以官方最新公示为准。
5. 全站不承诺收益。