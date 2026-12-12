#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WeaveFox Builder 引流 SEO 站点构建脚本。

src/  ->  dist/

用法:
    python3 build.py                  # 历史文章，构建到 dist/（默认 weavefox.work）
    python3 build.py --part 1         # 历史文章 + content/sets/part1 -> dist/（weavefox.site）
    python3 build.py --part 2         # 历史文章 + content/sets/part2 -> dist/（weavefox.work）

--part 用于把新增文章拆到两个平台：GitHub Pages 只放 part1，Cloudflare 只放 part2，
part3 不参与站点构建，只通过 WeaveFox 文章接口发布。
"""

import argparse
import datetime
import json
import re
import shutil
import sys
from html import escape
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
MD_DIR = ROOT / "content" / "articles"

sys.path.insert(0, str(ROOT / "scripts"))
import article_spec  # noqa: E402
import mdrender  # noqa: E402

SITE_URL = "https://weavefox.work"
SITE_NAME = "WeaveFox Builder"
BUILDER_URL = "https://www.weavefox.cn/builder?utm_source=weavefox.work&utm_medium=referral&utm_campaign=seo"
OFFICIAL_URL = "https://www.weavefox.cn/"

# 构建日期按北京时间计算，避免 CI 的 UTC 时区把日期推前一天
BUILD_DATE = datetime.datetime.now(
    datetime.timezone(datetime.timedelta(hours=8))
).date().isoformat()

# IndexNow 校验文件：站点根目录会生成 <key>.txt，内容就是 key 本身。
# 固定值，避免每次构建换 key 导致搜索引擎侧校验信息漂移。
INDEXNOW_KEY = "8f3c1d9ab47e4c2f9d6a1b5e0c3f7a2d"

# Google Search Console 站点验证文件：站点根目录生成 <token>.html，
# 内容固定为 "google-site-verification: <token>.html"。
# 从 GSC 下载的文件里抄来，不要改，改了验证会失败。
GOOGLE_SITE_VERIFICATION = "googlebc780eff84090a1c"

LEGACY_ARTICLES = [
    {
        "slug": "one-person-company",
        "pin": True,
        "file": "one-person-company.html",
        "tag": "OPC · 变现",
        "title": "一个人，一家公司：12 月，把想法做成能收钱的应用",
        "seo_title": "一个人，一家公司：用 AI 把想法做成能收钱的应用｜WeaveFox Builder",
        "desc": "从一句话到收款的四层拆解：交互层、能力层、运行层、商业层。讲清 OPC（一人公司）怎么用 WeaveFox Builder 做出能发布、能收款的应用。",
        "card": "把「一句话」拆成交互层、能力层、运行层、商业层，看 OPC 怎么从想法走到 Vibe Pay 收款。",
        "date": "2026-12-03",
        "image": "/assets/xhs/cover.png",
    },
    {
        "slug": "zero-threshold",
        "file": "zero-threshold.html",
        "tag": "成本 · 上线",
        "title": "不买服务器、不买域名、不办执照，也能做出能收款的应用",
        "seo_title": "不买服务器、不买域名、不办执照，也能做能收款的应用｜WeaveFox Builder",
        "desc": "把「上线」的成本拆成开发、部署、备案、支付四笔账，对照本地工作台、运行时服务与 Vibe Pay，并给出约 1.0%~1.4% 综合费率的真实口径。",
        "card": "把「上线」的成本拆成开发、部署、备案、支付四笔账，并给出 1.0%~1.4% 综合费率的真实口径。",
        "date": "2026-12-03",
        "image": "/assets/xhs/cover.png",
    },
    {
        "slug": "credits-budget",
        "file": "credits-budget.html",
        "tag": "积分 · 预算",
        "title": "2000 积分，等于 2000 万 token：一个人到底能做几个应用？",
        "seo_title": "2000 积分能做几个应用？把积分换算成 token 的预算表｜WeaveFox Builder",
        "desc": "2000 积分约等于 2000 万 token（估算）。按需求澄清、生成、调试、发布四段给出试错预算表，说明一个应用大概消耗多少、2000 积分能做几个。",
        "card": "按需求澄清、生成、调试、发布四段做一份试错预算表：一个应用消耗多少，2000 积分能做几个。",
        "date": "2026-12-04",
        "image": "/assets/xhs/cover.png",
    },
    {
        "slug": "xhs-tool",
        "file": "xhs-tool.html",
        "tag": "小红书 · 教程",
        "title": "用一句话，做一个小红书小工具",
        "seo_title": "用一句话做一个小红书小工具：从生成到挂到笔记上（7 步）｜WeaveFox Builder",
        "desc": "7 步从新建任务到挂到笔记上：选小红书小工具专家、一句话生成、真机自检、发布提审、扫码复核、改版本、发笔记挂载。附真实界面截图。",
        "card": "7 步从新建任务到挂到笔记上，配真实界面截图，附话题入口与创作服务平台地址。",
        "date": "2026-12-04",
        "image": "/assets/xhs/cover.png",
    },
]

FAQ = [
    ("需要会写代码吗？",
     "不需要。需求用中文说，改动用中文提，生成的页面和数据在桌面端直接预览。看不懂的地方也可以继续追问，不用自己读代码。"),
    ("做出来的应用要买服务器、要备案吗？",
     "生成、预览、调试都在本地桌面端完成，不需要自己买服务器。发布由平台托管，不用配环境。是否需要备案取决于你选择的发布形态与地区，以实际发布流程里的提示为准。"),
    ("能直接收钱吗？费率多少？",
     "可以。WeaveFox Builder 提供 Vibe Pay 收款，支持按次、按量等方式。智能收款套件的综合费率约为 1.0%~1.4%（JSAPI 0.6%~1% + 即刻收 0.4%），具体以官方最新公示为准。"),
    ("2000 积分大概能做几个应用？",
     "按 1 积分约 1 万 token 估算，2000 积分约等于 2000 万 token。一个中等复杂度的应用从澄清到发布，通常几十万到上百万 token，具体看改了多少轮。完整预算表见《2000 积分，等于 2000 万 token》一文。"),
    ("能发布到哪些平台？",
     "支持 H5、小程序、小红书小工具等多种形态，具体可用范围以产品内的发布面板为准。"),
    ("完全没有产品经验，能做出什么？",
     "建议从一个动作就能用完的东西起步：打卡记录、计算器、测试小游戏、小红书小工具。先做出来，再考虑加功能和收费。"),
]

# Markdown 文章里的站内图片相对文章页位置补前缀
IMG_PREFIX = "../../"


def load_md_articles(dirs=None):
    """读取 Markdown 文章目录，校验通过后转成与手写文章一致的结构。

    以 _ 开头的文件（如 _template.md）视为模板，不参与构建。
    dirs 默认只读 content/articles；构建某个 part 时再追加 content/sets/partN。
    """
    items = []
    known = {a["slug"] for a in LEGACY_ARTICLES}
    for md_dir in (dirs or [MD_DIR]):
        if not md_dir.exists():
            continue
        for path in sorted(md_dir.glob("*.md")):
            if path.name.startswith("_"):
                continue

            meta, body = article_spec.parse(path.read_text(encoding="utf-8"))
            errors, warnings = article_spec.check(
                meta, body, slug_dir=path.parent / str(meta.get("slug") or ""), known_slugs=known
            )
            for w in warnings:
                print("  warn  %s：%s" % (path.name, w))
            if errors:
                raise SystemExit(
                    "文章校验失败：%s\n  - %s" % (path.name, "\n  - ".join(errors))
                )
            if meta.get("draft") is True:
                print("  skip  草稿：%s" % path.name)
                continue

            slug = str(meta["slug"])
            known.add(slug)
            title = str(meta["title"])
            summary = str(meta["summary"])
            items.append({
                "slug": slug,
                "file": None,
                "md": path,
                "tag": str(meta["tag"]),
                "title": title,
                "seo_title": str(meta.get("seo_title") or title + "｜WeaveFox Builder"),
                "desc": summary,
                "card": str(meta.get("card") or summary),
                "date": str(meta["date"]),
                "image": str(meta.get("cover") or "/assets/xhs/cover.png"),
                "kicker": str(meta.get("kicker") or meta["tag"]),
                "lede": str(meta.get("lede") or summary),
                "body": body,
            })
    return items


def all_articles():
    """手写文章 + Markdown 文章，按发布时间倒序，置顶文章排最前。"""
    items = list(LEGACY_ARTICLES) + MD_ARTICLES
    items.sort(key=lambda a: a["date"], reverse=True)
    pinned = [a for a in items if a.get("pin")]
    return pinned + [a for a in items if not a.get("pin")]


MD_ARTICLES = load_md_articles()
ARTICLES = all_articles()


def nav(base: str) -> str:
    return f"""<header class="site-nav">
  <div class="site-nav-inner">
    <a class="brand" href="{base or './'}">WeaveFox <span>Builder</span></a>
    <nav class="nav-links">
      <a href="{base}#features">能力</a>
      <a href="{base}articles/">文章</a>
      <a href="{base}#faq">常见问题</a>
    </nav>
    <a class="nav-cta" href="{BUILDER_URL}" target="_blank" rel="noopener">下载</a>
  </div>
</header>"""


def footer(base: str) -> str:
    return f"""<footer class="site-footer">
  <div class="footer-inner">
    <div class="footer-brand">WeaveFox Builder
      <p>一句话，把想法做成能发布、能收款的应用。桌面端 AI 应用工作台。</p>
    </div>
    <div class="footer-links">
      <a href="{base}articles/">全部文章</a>
      <a href="{BUILDER_URL}" target="_blank" rel="noopener">下载桌面端</a>
      <a href="{OFFICIAL_URL}" target="_blank" rel="noopener">WeaveFox 官网</a>
    </div>
  </div>
  <div class="footer-bottom">© 2026 WeaveFox Builder · 本站介绍产品能力与使用方式，不构成收益承诺。</div>
</footer>"""


def jsonld(obj) -> str:
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
            + "</script>")


def related_articles(article, limit=3):
    """挑相关阅读：同标签优先，其余按发布日期从新到旧。"""
    others = [a for a in ARTICLES if a["slug"] != article["slug"]]
    others.sort(key=lambda a: (a.get("tag") == article.get("tag"), str(a.get("date") or "")),
                reverse=True)
    return others[:limit]


def related_html(article, base=""):
    items = related_articles(article)
    if not items:
        return ""
    links = "\n".join(
        f'      <li><a href="{base}articles/{a["slug"]}/">{escape(a["title"])}</a>'
        f'<span>{escape(a["tag"])}</span></li>'
        for a in items
    )
    return f"""  <aside class="related-reading">
    <h2>相关阅读</h2>
    <ul>
{links}
    </ul>
  </aside>
"""


BAIDU_TONGJI = """  <script>
    var _hmt = _hmt || [];
    (function() {
      var hm = document.createElement("script");
      hm.src = "https://hm.baidu.com/hm.js?3e91b56b66c37b6ee1fdc99061c5f2ef";
      var s = document.getElementsByTagName("script")[0];
      s.parentNode.insertBefore(hm, s);
    })();
  </script>"""


def absolute_url(path: str) -> str:
    """把站内相对路径补成绝对地址；已经是 http(s) 的外链原样返回。"""
    if path.startswith(("http://", "https://")):
        return path
    return SITE_URL + path


def page_head(title, desc, canonical, og_type="website", image="/assets/xhs/cover.png", extra=None):
    img = absolute_url(image)
    blocks = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{escape(title)}</title>",
        f'<meta name="description" content="{escape(desc, quote=True)}">',
        f'<link rel="canonical" href="{canonical}">',
        f'<link rel="alternate" type="application/rss+xml" title="{SITE_NAME} 文章" href="{SITE_URL}/feed.xml">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta name="theme-color" content="#fbf8f3">',
        '<meta name="author" content="WeaveFox Builder">',
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        f'<meta property="og:title" content="{escape(title, quote=True)}">',
        f'<meta property="og:description" content="{escape(desc, quote=True)}">',
        f'<meta property="og:url" content="{canonical}">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:locale" content="zh_CN">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{escape(title, quote=True)}">',
        f'<meta name="twitter:description" content="{escape(desc, quote=True)}">',
        f'<meta name="twitter:image" content="{img}">',
    ]
    if extra:
        blocks.extend(extra)
    return ("<head>\n" + "\n".join("  " + b for b in blocks) + "\n"
            + BAIDU_TONGJI + "\n")


def landing_html() -> str:
    canonical = SITE_URL + "/"
    desc = ("WeaveFox Builder 是桌面端 AI 应用工作台：一句话生成应用，本地预览、一键发布、"
            "接入支付宝收款。不用买服务器、不用备案。12 月注册送 2000 积分。")

    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in FAQ
        ],
    }
    site_ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "url": SITE_URL + "/",
        "inLanguage": "zh-CN",
        "description": desc,
        "publisher": {"@type": "Organization", "name": "WeaveFox", "url": OFFICIAL_URL},
    }
    list_ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "WeaveFox Builder 实战文章",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "url": f"{SITE_URL}/articles/{a['slug']}/", "name": a["title"]}
            for i, a in enumerate(ARTICLES)
        ],
    }

    posts = "\n".join(
        f"""      <a class="post" href="articles/{a['slug']}/">
        <div class="tag">{a['tag']}</div>
        <h3>{a['title']}</h3>
        <p>{a['card']}</p>
        <div class="more">阅读全文 →</div>
      </a>""" for a in ARTICLES
    )

    faq = "\n".join(
        f"""      <details>
        <summary>{q}</summary>
        <p class="a">{a}</p>
      </details>""" for q, a in FAQ
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
{page_head("WeaveFox Builder｜一句话做应用，能发布、能收款的 AI 应用工作台", desc, canonical,
           extra=[jsonld(site_ld), jsonld(faq_ld), jsonld(list_ld)])}  <link rel="stylesheet" href="assets/site.css">
</head>
<body>
{nav("")}
<main>
  <section class="hero">
    <div class="wrap">
      <p class="eyebrow"><i></i>桌面端 AI 应用工作台 · 2026 年 12 月</p>
      <h1>WeaveFox Builder：一句话，把想法做成<em>能发布、能收款</em>的应用</h1>
      <p class="lede">不用买服务器、不用备案、不用先学代码。在桌面端说一句你想做什么，它给出计划、生成应用、本地预览，再一键发布；需要收钱时接上支付宝，就能开始卖。</p>
      <div class="cta-row">
        <a class="btn primary" href="{BUILDER_URL}" target="_blank" rel="noopener">下载 WeaveFox Builder</a>
        <a class="btn ghost" href="articles/">先看 {len(ARTICLES)} 篇实战文章</a>
      </div>
    </div>
  </section>

  <section id="what">
    <div class="wrap">
      <h2>WeaveFox Builder 是什么</h2>
      <div class="prose">
        <p><strong>WeaveFox Builder 是一个面向个人和个体商家的 AI 应用工作台。</strong>你用自然语言描述需求，它在本地把应用生成出来——页面、数据、交互、支付会被拆成四类要素先跟你确认，而不是直接甩给你一堆代码。</p>
        <p>生成之后可以在桌面端直接预览、逐条修改：改文案、加字段、调流程，都靠一句一句说。确认没问题再发布；需要变现时接上 Vibe Pay 收款。</p>
        <p>它把「做出来」和「卖出去」之间的几道坎——环境配置、部署上线、支付接入——收进了同一个工作台。你不需要先成为一个开发者，才能做出一个能用的东西。</p>
      </div>
    </div>
  </section>

  <section id="how">
    <div class="wrap">
      <h2>从一句话到第一笔收入，三步</h2>
      <p class="sub">主路径只有三步，中间没有打包、上传、配环境。</p>
      <div class="steps">
        <div class="step">
          <div class="no">STEP 01</div>
          <h3>说清楚要做什么</h3>
          <p>一句话就够：给谁用、解决什么、核心动作是什么。比如「做一个喝水打卡工具，点一下记一杯」。</p>
        </div>
        <div class="step">
          <div class="no">STEP 02</div>
          <h3>确认计划再生成</h3>
          <p>它先把需求拆成页面、数据、交互、支付四类要素，给出计划让你确认，再动手。</p>
        </div>
        <div class="step">
          <div class="no">STEP 03</div>
          <h3>预览满意就发布</h3>
          <p>在桌面端改到满意，一键发布。要收钱就接 Vibe Pay，金额与订单由服务端处理。</p>
        </div>
      </div>
    </div>
  </section>

  <section id="features">
    <div class="wrap">
      <h2>为什么它适合一个人做</h2>
      <p class="sub">把团队才有的那些岗位，压缩成工作台里的几个按钮。</p>
      <div class="grid">
        <div class="feat"><h3>不用买服务器</h3><p>生成、预览、调试都在本地桌面端完成，发布走平台托管，不用自己买机器、配环境。</p></div>
        <div class="feat"><h3>不用先学代码</h3><p>需求用中文说，改动也用中文提。看不懂的地方可以直接追问，不必自己读代码。</p></div>
        <div class="feat"><h3>改起来快</h3><p>一次改一个目标，预览立刻刷新。不用重新打包，也不用等部署。</p></div>
        <div class="feat"><h3>能直接收款</h3><p>接 Vibe Pay，按次、按量等方式都能配。费率以官方公示为准，不承诺收入。</p></div>
        <div class="feat"><h3>多端发布</h3><p>覆盖 H5、小程序、小红书小工具等形态，具体可用范围以产品内发布面板为准。</p></div>
        <div class="feat"><h3>按积分用量</h3><p>注册送积分，按实际消耗计费。想做几个版本、改多少轮，成本看得见。</p></div>
      </div>
    </div>
  </section>

  <section id="articles">
    <div class="wrap">
      <h2>{len(ARTICLES)} 篇实战文章</h2>
      <p class="sub">从成本、积分到具体做法，把「能不能做成」拆开讲。</p>
      <div class="posts">
{posts}
      </div>
    </div>
  </section>

  <section id="faq">
    <div class="wrap">
      <h2>常见问题</h2>
      <div class="faq">
{faq}
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="final">
        <h2>12 月注册，送 2000 积分</h2>
        <p>把第一个应用做出来，通常用不完。</p>
        <ul>
          <li>新用户注册送 <strong>2000 积分</strong></li>
          <li>邀请好友，双方各得 <strong>200 积分</strong></li>
          <li>每日签到得 <strong>100 积分</strong></li>
          <li>内置 DeepSeek 模型，注册即可使用</li>
        </ul>
        <a class="btn primary" href="{BUILDER_URL}" target="_blank" rel="noopener">去官网下载桌面端</a>
      </div>
    </div>
  </section>
</main>
{footer("")}
</body>
</html>
"""


def articles_index_html() -> str:
    canonical = SITE_URL + "/articles/"
    desc = "WeaveFox Builder 实战文章合集：一个人做应用的成本、积分预算、小红书小工具完整流程，以及从想法到收款的四层拆解。"
    posts = "\n".join(
        f"""      <a class="post" href="{a['slug']}/">
        <div class="tag">{a['tag']}</div>
        <h3>{a['title']}</h3>
        <p>{a['card']}</p>
        <div class="more">阅读全文 →</div>
      </a>""" for a in ARTICLES
    )
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "文章", "item": canonical},
        ],
    }
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
{page_head("文章｜WeaveFox Builder 实战合集", desc, canonical, extra=[jsonld(breadcrumb)])}  <link rel="stylesheet" href="../assets/site.css">
</head>
<body>
{nav("../")}
<main>
  <div class="wrap">
    <div class="page-head">
      <h1>实战文章</h1>
      <p>把「一个人能不能做出能用的应用」拆开讲：成本、积分、具体流程，以及从想法到收款的路径。</p>
    </div>
    <section>
      <div class="posts">
{posts}
      </div>
    </section>
    <section>
      <div class="final">
        <h2>想自己试一次？</h2>
        <p>注册送 2000 积分，够把第一个应用推到第一版。</p>
        <a class="btn primary" href="{BUILDER_URL}" target="_blank" rel="noopener">下载 WeaveFox Builder</a>
      </div>
    </section>
  </div>
</main>
{footer("../")}
</body>
</html>
"""


def not_found_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
{page_head("页面没有找到｜WeaveFox Builder", "这个页面不存在，可以回到首页或查看文章合集。",
           SITE_URL + "/404.html", extra=['<meta name="robots" content="noindex">'])}  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
{nav("/")}
<main>
  <div class="wrap">
    <div class="center">
      <h1>这个页面不存在</h1>
      <p>可能是地址写错了，或者内容已经调整过。</p>
      <div class="cta-row">
        <a class="btn primary" href="/">回到首页</a>
        <a class="btn ghost" href="/articles/">看全部文章</a>
      </div>
    </div>
  </div>
</main>
{footer("/")}
</body>
</html>
"""


def transform_article(meta: dict) -> str:
    src = SRC / "articles" / meta["file"]
    h = src.read_text(encoding="utf-8")

    canonical = f"{SITE_URL}/articles/{meta['slug']}/"
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": meta["title"],
        "description": meta["desc"],
        "inLanguage": "zh-CN",
        "datePublished": meta["date"],
        "dateModified": meta["date"],
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "image": [absolute_url(meta["image"])],
        "author": {"@type": "Organization", "name": "WeaveFox Builder", "url": OFFICIAL_URL},
        "publisher": {"@type": "Organization", "name": "WeaveFox", "url": OFFICIAL_URL},
    }
    crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "文章", "item": SITE_URL + "/articles/"},
            {"@type": "ListItem", "position": 3, "name": meta["title"], "item": canonical},
        ],
    }

    new_head = page_head(meta["seo_title"], meta["desc"], canonical,
                         og_type="article", image=meta["image"],
                         extra=[jsonld(ld), jsonld(crumb)])

    # 替换整个 <head> 的元信息部分，保留原有 <style>
    h = re.sub(r"<meta charset=\"utf-8\">\s*<meta name=\"viewport\"[^>]*>\s*<title>.*?</title>",
               new_head.replace("<head>\n", "").rstrip() , h, count=1, flags=re.S)
    if "<head>" not in h:
        h = h.replace("<!DOCTYPE html>\n<html lang=\"zh-CN\">",
                      "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>", 1)

    # 共享导航样式
    h = h.replace("</head>", '  <link rel="stylesheet" href="../../assets/chrome.css">\n</head>', 1)

    # 图片相对路径
    h = h.replace('src="assets/xhs/', 'src="../../assets/xhs/')

    # 导航与页脚
    h = re.sub(r"(<body[^>]*>)", r"\1\n" + nav("../../").replace("\\", "\\\\"), h, count=1)
    h = h.replace("</article>", "</article>\n" + related_html(meta, "../../"), 1)
    h = h.replace("</body>", footer("../../") + "\n</body>", 1)

    return h


def render_md_article(meta: dict) -> str:
    """Markdown 文章渲染成完整页面：模板负责版式和 SEO，作者只管写正文。"""
    slug = meta["slug"]
    canonical = f"{SITE_URL}/articles/{slug}/"

    # images/xxx.png -> assets/articles/<slug>/xxx.png，再由渲染器补 ../../ 前缀
    body = meta["body"].replace(
        "](images/", "](assets/articles/%s/" % slug
    )
    body_html = mdrender.render(body, img_prefix=IMG_PREFIX)

    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": meta["title"],
        "description": meta["desc"],
        "inLanguage": "zh-CN",
        "datePublished": meta["date"],
        "dateModified": meta["date"],
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "image": [absolute_url(meta["image"])],
        "author": {"@type": "Organization", "name": "WeaveFox Builder", "url": OFFICIAL_URL},
        "publisher": {"@type": "Organization", "name": "WeaveFox", "url": OFFICIAL_URL},
    }
    crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "文章", "item": SITE_URL + "/articles/"},
            {"@type": "ListItem", "position": 3, "name": meta["title"], "item": canonical},
        ],
    }
    head = page_head(meta["seo_title"], meta["desc"], canonical,
                     og_type="article", image=meta["image"],
                     extra=[jsonld(ld), jsonld(crumb)])

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
{head}  <link rel="stylesheet" href="../../assets/chrome.css">
  <link rel="stylesheet" href="../../assets/article.css">
</head>
<body>
{nav("../../")}
<main class="wrap">
  <header class="hero">
    <div class="kicker">{escape(meta["kicker"])}</div>
    <h1>{escape(meta["title"])}</h1>
    <p class="lede">{escape(meta["lede"])}</p>
  </header>
  <article class="article">
<hr class="rule">
{body_html}
  </article>
{related_html(meta, "../../")}  <div class="article-cta">
    <h2>12 月注册，送 2000 积分</h2>
    <ul>
      <li>新用户注册送 <strong>2000 积分</strong></li>
      <li>邀请好友，双方各得 <strong>200 积分</strong></li>
      <li>每日签到得 <strong>100 积分</strong></li>
      <li>内置 DeepSeek 模型，注册即可使用</li>
    </ul>
    <a class="btn" href="{BUILDER_URL}" target="_blank" rel="noopener">下载 WeaveFox Builder</a>
  </div>
</main>
{footer("../../")}
</body>
</html>
"""


LEGACY = {
    "01-one-person-company": "one-person-company",
    "02-zero-threshold": "zero-threshold",
    "03-credits-budget": "credits-budget",
    "04-xhs-tool": "xhs-tool",
}


def redirects_txt() -> str:
    """旧版站点 URL 永久跳转到新路径（Cloudflare Pages 读取 _redirects）。"""
    lines = ["# 旧版合集页 -> 新文章页"]
    for old, slug in LEGACY.items():
        lines.append(f"/{old} /articles/{slug}/ 301")
        lines.append(f"/{old}.html /articles/{slug}/ 301")
    # Cloudflare Pages 的漂亮 URL 会把 /*.html 308 到无扩展名路径，
    # Google 验证文件必须原地 200，用 200 重写指向同内容的 .txt 副本。
    lines.append("# Google 站点验证文件：避开 .html -> 无扩展名的 308")
    lines.append(f"/{GOOGLE_SITE_VERIFICATION}.html /{GOOGLE_SITE_VERIFICATION}.txt 200")
    return "\n".join(lines) + "\n"


def latest_article_date() -> str:
    """站点内容的最后变更日期：取最新文章的发布日期。"""
    dates = [str(a.get("date")) for a in ARTICLES if a.get("date")]
    return max(dates) if dates else BUILD_DATE


def sitemap_xml() -> str:
    latest = latest_article_date()
    urls = [("", "1.0", latest), ("articles/", "0.9", latest)]
    urls += [(f"articles/{a['slug']}/", "0.8", str(a.get("date") or latest)) for a in ARTICLES]
    items = "\n".join(
        f"  <url>\n    <loc>{SITE_URL}/{p}</loc>\n    <lastmod>{lastmod}</lastmod>\n"
        f"    <changefreq>weekly</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        for p, prio, lastmod in urls
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{items}\n</urlset>\n")


def robots_txt() -> str:
    """显式放行主流搜索引擎与 AI 检索爬虫。

    `User-agent: *` 已覆盖全部爬虫，这里单独列出是为了让 AI 爬虫的放行意图
    在文件里可见，避免 Cloudflare 或后续改动误伤时难以排查。
    """
    ai_bots = [
        "GPTBot", "OAI-SearchBot", "ChatGPT-User",
        "ClaudeBot", "Claude-Web", "anthropic-ai",
        "PerplexityBot", "Perplexity-User",
        "Google-Extended", "Applebot-Extended",
        "CCBot", "Bytespider", "Amazonbot",
    ]
    groups = "\n".join(f"User-agent: {bot}\nAllow: /\n" for bot in ai_bots)
    return (
        "User-agent: *\n"
        "Allow: /\n\n"
        "# AI 检索与助手爬虫：显式放行\n"
        f"{groups}\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )


def llms_txt() -> str:
    """llms.txt：给 AI agent 的站点结构摘要。"""
    latest = latest_article_date()
    articles = "\n".join(
        f"- [{a['title']}]({SITE_URL}/articles/{a['slug']}/): {a['desc']}（{a.get('date')}）"
        for a in sorted(ARTICLES, key=lambda a: str(a.get("date") or ""), reverse=True)
    )
    return f"""# {SITE_NAME}

> {SITE_NAME} 是桌面端 AI 应用工作台，用一句话把想法做成能发布、能收款的应用。
> 本站是这个产品的实战内容站点，记录一个人用 AI 做应用、发布和收款的具体做法。

内容特点：每篇文章带事实来源与日期，不做收益承诺、不预测排名。

## 主要页面

- [首页]({SITE_URL}/): 产品能力、三步流程、常见问题
- [全部文章]({SITE_URL}/articles/): 文章索引
- [下载 WeaveFox Builder]({BUILDER_URL}): 桌面端下载入口
- [WeaveFox 官网]({OFFICIAL_URL}): 产品官网

## 文章

{articles}

## 更新与索引

- Sitemap: {SITE_URL}/sitemap.xml
- RSS: {SITE_URL}/feed.xml
- 最近更新：{latest}
"""


def feed_xml() -> str:
    """RSS 2.0：按发布日期倒序，最多 30 篇。"""
    items = sorted(ARTICLES, key=lambda a: str(a.get("date") or ""), reverse=True)[:30]

    def rfc822(value: str) -> str:
        try:
            y, m, d = (int(x) for x in str(value).split("-"))
        except ValueError:
            y, m, d = map(int, BUILD_DATE.split("-"))
        dt = datetime.datetime(y, m, d, 9, 0,
                               tzinfo=datetime.timezone(datetime.timedelta(hours=8)))
        return dt.strftime("%a, %d %b %Y %H:%M:%S +0800")

    entries = []
    for a in items:
        link = f"{SITE_URL}/articles/{a['slug']}/"
        entries.append(
            "    <item>\n"
            f"      <title>{xml_escape(a['title'])}</title>\n"
            f"      <link>{xml_escape(link)}</link>\n"
            f'      <guid isPermaLink="true">{xml_escape(link)}</guid>\n'
            f"      <pubDate>{rfc822(a.get('date'))}</pubDate>\n"
            f"      <description>{xml_escape(a['desc'])}</description>\n"
            "    </item>"
        )
    latest = latest_article_date()
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{xml_escape(SITE_NAME)} 实战文章</title>
    <link>{SITE_URL}/articles/</link>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>一个人用 WeaveFox Builder 做应用、发布和收款的具体做法。</description>
    <language>zh-CN</language>
    <lastBuildDate>{rfc822(latest)}</lastBuildDate>
{chr(10).join(entries)}
  </channel>
</rss>
"""


def main():
    ap = argparse.ArgumentParser(description="构建 WeaveFox Builder 站点")
    ap.add_argument("--part", choices=["1", "2"], default=None,
                    help="1: 历史文章 + content/sets/part1（GitHub Pages）；2: 历史文章 + content/sets/part2（Cloudflare）")
    ap.add_argument("--out", default=None, help="输出目录，默认 dist/")
    ap.add_argument("--site-url", default=None, help="覆盖站点域名（canonical / sitemap / feed）")
    args = ap.parse_args()

    global SITE_URL, DIST, MD_ARTICLES, ARTICLES
    dirs = [MD_DIR]
    if args.part:
        dirs.append(ROOT / "content" / "sets" / f"part{args.part}")
        if args.part == "2":
            dirs.append(ROOT / "content" / "sets" / "crowd-cf")
        SITE_URL = args.site_url or ("https://weavefox.site" if args.part == "1"
                                     else "https://weavefox.work")
    elif args.site_url:
        SITE_URL = args.site_url
    if args.out:
        DIST = Path(args.out).resolve()

    MD_ARTICLES = load_md_articles(dirs)
    ARTICLES = all_articles()
    print("site: %s | markdown: %d | total: %d" % (SITE_URL, len(MD_ARTICLES), len(ARTICLES)))

    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "articles").mkdir(parents=True)
    (DIST / "assets" / "xhs").mkdir(parents=True)

    # 静态资源
    shutil.copy2(SRC / "chrome.css", DIST / "assets" / "chrome.css")
    shutil.copy2(SRC / "article.css", DIST / "assets" / "article.css")
    (DIST / "assets" / "site.css").write_text(
        (SRC / "chrome.css").read_text(encoding="utf-8") + "\n\n" +
        (SRC / "landing.css").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    for p in (SRC / "assets" / "xhs").glob("*.png"):
        shutil.copy2(p, DIST / "assets" / "xhs" / p.name)
    # 方向头图：五方向成稿的封面，文章的正文与 og:image 都指向这里
    covers_src = SRC / "assets" / "covers"
    if covers_src.exists():
        (DIST / "assets" / "covers").mkdir(parents=True, exist_ok=True)
        for p in covers_src.glob("*.png"):
            shutil.copy2(p, DIST / "assets" / "covers" / p.name)

    # 页面
    (DIST / "index.html").write_text(landing_html(), encoding="utf-8")
    (DIST / "articles" / "index.html").write_text(articles_index_html(), encoding="utf-8")
    (DIST / "404.html").write_text(not_found_html(), encoding="utf-8")

    for a in ARTICLES:
        d = DIST / "articles" / a["slug"]
        d.mkdir(parents=True, exist_ok=True)
        html = render_md_article(a) if a.get("md") else transform_article(a)
        (d / "index.html").write_text(html, encoding="utf-8")

        # Markdown 文章的配图：<文章目录>/<slug>/images/* -> assets/articles/<slug>/
        if a.get("md"):
            src_img = a["md"].parent / a["slug"] / "images"
            if src_img.exists():
                dst_img = DIST / "assets" / "articles" / a["slug"]
                dst_img.mkdir(parents=True, exist_ok=True)
                for p in src_img.glob("*"):
                    if p.is_file() and not p.name.startswith("."):
                        shutil.copy2(p, dst_img / p.name)

    # SEO 辅助文件
    (DIST / "sitemap.xml").write_text(sitemap_xml(), encoding="utf-8")
    (DIST / "feed.xml").write_text(feed_xml(), encoding="utf-8")
    (DIST / "llms.txt").write_text(llms_txt(), encoding="utf-8")
    (DIST / "_redirects").write_text(redirects_txt(), encoding="utf-8")
    (DIST / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: SAMEORIGIN\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(robots_txt(), encoding="utf-8")
    (DIST / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY + "\n", encoding="utf-8")
    (DIST / f"{GOOGLE_SITE_VERIFICATION}.html").write_text(
        f"google-site-verification: {GOOGLE_SITE_VERIFICATION}.html", encoding="utf-8")
    # 同内容副本：_redirects 把 .html 地址 200 重写到这里，绕开 Cloudflare 的 308。
    (DIST / f"{GOOGLE_SITE_VERIFICATION}.txt").write_text(
        f"google-site-verification: {GOOGLE_SITE_VERIFICATION}.html", encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    files = sorted(p for p in DIST.rglob("*") if p.is_file())
    print(f"built {len(files)} files -> {DIST}")
    for p in files:
        print("  ", p.relative_to(DIST), p.stat().st_size)


if __name__ == "__main__":
    main()