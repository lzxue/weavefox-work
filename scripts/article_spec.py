"""文章契约：frontmatter 解析 + 校验规则。

build.py 和 scripts/check_articles.py 共用，保证「构建时拦得住」和「自检时提示一致」。
"""

import re
from pathlib import Path

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

REQUIRED = ("title", "slug", "date", "tag", "summary")

# 对外承诺类禁用词：文章不得承诺收益
FORBIDDEN = (
    "保证收益", "稳赚", "躺赚", "包赚", "零风险", "保证赚钱", "月入过万",
    "轻松月入", "一定赚钱", "必赚",
)

# 与当前活动口径冲突的旧表述
STALE = (
    ("注册送 1000 积分", "12 月口径为新用户注册送 2000 积分"),
    ("送1000积分", "12 月口径为新用户注册送 2000 积分"),
    ("免费使用 DeepSeek", "若模型调用消耗积分，应写「用积分即可调用」"),
)


def parse(text: str):
    """解析 --- 包裹的 frontmatter，返回 (meta, body)。"""
    if not text.startswith("---"):
        raise ValueError("缺少 frontmatter：文件开头需要 --- 包裹的元信息")
    end = text.find("\n---", 3)
    if end == -1:
        raise ValueError("frontmatter 没有结束标记 ---")

    meta = {}
    for line in text[3:end].split("\n"):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        key, sep, val = s.partition(":")
        if not sep:
            raise ValueError("frontmatter 行格式应为 `key: value`：%s" % s)
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        if val.lower() in ("true", "false"):
            val = val.lower() == "true"
        meta[key.strip()] = val

    body = text[end + 4:]
    return meta, body.lstrip("\n")


def body_text(body: str) -> str:
    """粗略统计正文字数（去掉 Markdown 标记）。"""
    plain = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)
    plain = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"[`*#>|:_~\-]+", " ", plain)
    return re.sub(r"\s+", "", plain)


def check(meta, body, slug_dir=None, known_slugs=None):
    """返回 (errors, warnings)。errors 非空时不应发布。"""
    errors, warnings = [], []

    for key in REQUIRED:
        if not meta.get(key):
            errors.append("缺少必填字段：%s" % key)
    if errors:
        return errors, warnings

    slug = str(meta["slug"])
    if not SLUG_RE.match(slug):
        errors.append("slug 只能用小写字母、数字和连字符：%s" % slug)
    if known_slugs and slug in known_slugs:
        errors.append("slug 已被占用：%s" % slug)
    if len(slug) > 60:
        errors.append("slug 过长（>60）：%s" % slug)

    if not DATE_RE.match(str(meta["date"])):
        errors.append("date 需要 YYYY-MM-DD 格式：%s" % meta["date"])

    title = str(meta["title"])
    if len(title) > 60:
        errors.append("title 超过 60 字（当前 %d），会被截断" % len(title))
    if len(title) < 10:
        warnings.append("title 偏短（%d 字），建议写清「给谁用、解决什么」" % len(title))

    seo_title = str(meta.get("seo_title") or "")
    if seo_title and len(seo_title) > 60:
        warnings.append("seo_title 超过 60 字（当前 %d），搜索结果里可能被截断" % len(seo_title))

    summary = str(meta["summary"])
    if len(summary) > 160:
        errors.append("summary 超过 160 字（当前 %d），会被用作 meta description" % len(summary))
    if len(summary) < 20:
        warnings.append("summary 偏短（%d 字），建议 40~120 字" % len(summary))

    if len(str(meta["tag"])) > 14:
        warnings.append("tag 超过 14 字，卡片上会换行")

    # 正文规则
    if re.search(r"^#\s+", body, flags=re.M):
        errors.append("正文不要写一级标题（#），页面标题由模板生成")
    for word in FORBIDDEN:
        if word in body:
            errors.append("正文出现收益承诺类表述「%s」，对外不能承诺收入" % word)
    for word, hint in STALE:
        if word in body:
            warnings.append("正文出现「%s」：%s" % (word, hint))
    if re.search(r"\]\(http://", body):
        errors.append("链接必须用 https://")

    words = len(body_text(body))
    if words < 800:
        warnings.append("正文约 %d 字，偏短；建议 1500 字以上更容易被收录" % words)

    if re.search(r"<(script|style|iframe)\b", body, flags=re.I):
        warnings.append("正文含 HTML 标签，优先用 Markdown 语法（表格、图片、提示块）")

    # 本地图片必须真实存在
    for src in re.findall(r"!\[[^\]]*\]\(([^)\s]+)", body):
        if re.match(r"^(https?:)?//", src) or src.startswith("data:"):
            continue
        base = Path(slug_dir) if slug_dir else None
        if base is None:
            continue
        candidates = [base / src, base / "images" / Path(src).name]
        if not any(p.exists() for p in candidates):
            errors.append("图片不存在：%s（应放在 content/articles/%s/images/ 下）" % (src, slug))

    return errors, warnings