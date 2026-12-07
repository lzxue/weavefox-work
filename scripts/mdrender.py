"""极简 Markdown 渲染器：只覆盖本站文章用到的语法，零第三方依赖。

设计原则：
- 输出稳定的 HTML，不依赖第三方库，本地和 GitHub Actions 渲染结果一致
- 除标准 Markdown 外，额外支持两个指令块：:::stats（数据条）和 :::note/:::warn/:::tip（提示块）
- 一级标题统一降级为 h2（文章页的 h1 由模板生成）
"""

import re
from html import escape

_DIRECTIVE = re.compile(r"^:::(stats|note|warn|tip)\s*$")
_TABLE_SEP = re.compile(r"^\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?$")
_UL = re.compile(r"^(\s*)[-*+]\s+(.*)$")
_OL = re.compile(r"^(\s*)\d+\.\s+(.*)$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_HR = re.compile(r"^([-*_])\s*(?:\1\s*){2,}$")
_IMG_ONLY = re.compile(r"^!\[([^\]]*)\]\((\S+?)(?:\s+\"([^\"]*)\")?\)$")

# 站位符用来在转义后再还原行内 HTML
_TOKEN = re.compile(r"\x00(\d+)\x00")


def _inline(text: str, img_prefix: str = "") -> str:
    """行内元素：先整体转义，再用站位符插入生成的标签，避免二次转义。"""
    store = []

    def keep(html):
        store.append(html)
        return "\x00%d\x00" % (len(store) - 1)

    s = escape(text, quote=False)
    # 行内代码优先，内部不再解析
    s = re.sub(r"`([^`]+)`", lambda m: keep("<code>%s</code>" % m.group(1)), s)
    # 图片与链接
    s = re.sub(
        r"!\[([^\]]*)\]\((\S+?)(?:\s+&quot;([^&]*)&quot;)?\)|!\[([^\]]*)\]\((\S+?)(?:\s+\"([^\"]*)\")?\)",
        lambda m: keep(_image_tag(
            m.group(1) if m.group(1) is not None else m.group(4),
            m.group(2) if m.group(2) is not None else m.group(5),
            m.group(3) if m.group(3) is not None else m.group(6),
            img_prefix,
        )),
        s,
    )
    s = re.sub(
        r"\[([^\]]+)\]\((\S+?)\)",
        lambda m: keep('<a href="%s">%s</a>' % (escape(m.group(2), quote=True), m.group(1))),
        s,
    )
    # 强调
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"~~(.+?)~~", r"<del>\1</del>", s)
    s = re.sub(r"(?<![\*\w])\*([^*\n]+?)\*(?![\*\w])", r"<em>\1</em>", s)

    def restore(m):
        return store[int(m.group(1))]

    return _TOKEN.sub(restore, s)


def _resolve_src(src: str, img_prefix: str) -> str:
    if not img_prefix:
        return src
    if re.match(r"^(https?:)?//", src) or src.startswith("data:"):
        return src
    # 文章页位于 /articles/<slug>/，站内资源统一加前缀
    return img_prefix + src.lstrip("/")


def _image_tag(alt: str, src: str, caption, img_prefix: str) -> str:
    src = _resolve_src(src, img_prefix)
    caption_html = "<figcaption>%s</figcaption>" % escape(caption) if caption else ""
    return (
        '<figure class="fig"><img src="%s" alt="%s" loading="lazy">%s</figure>'
        % (escape(src, quote=True), escape(alt, quote=True), caption_html)
    )


def _cells(line: str):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def _table(header, rows, img_prefix) -> str:
    head = "".join("<th>%s</th>" % _inline(c, img_prefix) for c in header)
    body = "\n".join(
        "<tr>%s</tr>" % "".join("<td>%s</td>" % _inline(c, img_prefix) for c in r)
        for r in rows
    )
    return (
        '<div class="table-wrap"><table>\n<thead><tr>%s</tr></thead>\n'
        "<tbody>\n%s\n</tbody>\n</table></div>" % (head, body)
    )


def _stats(lines, img_prefix) -> str:
    cards = []
    for raw in lines:
        if not raw.strip():
            continue
        parts = [p.strip() for p in raw.split("|")]
        num = parts[0] if parts else ""
        unit = parts[1] if len(parts) > 1 else ""
        cap = parts[2] if len(parts) > 2 else ""
        cards.append(
            '<div class="stat"><div class="num">%s</div><div class="unit">%s</div>'
            '<div class="cap">%s</div></div>' % (_inline(num, img_prefix), escape(unit), escape(cap))
        )
    return '<div class="stats">%s</div>' % "".join(cards)


def render(text: str, img_prefix: str = "") -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out = []
    i, n = 0, len(lines)

    while i < n:
        raw = lines[i]
        s = raw.strip()

        if not s:
            i += 1
            continue

        # 代码块
        if s.startswith("```"):
            lang = s[3:].strip()
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            cls = ' class="language-%s"' % escape(lang) if lang else ""
            out.append("<pre><code%s>%s</code></pre>" % (cls, escape("\n".join(buf))))
            continue

        # 指令块
        m = _DIRECTIVE.match(s)
        if m:
            kind = m.group(1)
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith(":::"):
                buf.append(lines[i])
                i += 1
            i += 1
            if kind == "stats":
                out.append(_stats(buf, img_prefix))
            else:
                out.append(
                    '<div class="callout %s">%s</div>' % (kind, render("\n".join(buf), img_prefix))
                )
            continue

        if _HR.match(s):
            out.append('<hr class="rule">')
            i += 1
            continue

        h = _HEADING.match(s)
        if h:
            # 一级标题降级为 h2；h2/h3 保持原层级
            level = max(2, min(len(h.group(1)), 3))
            out.append("<h%d>%s</h%d>" % (level, _inline(h.group(2), img_prefix), level))
            i += 1
            continue

        # 引用
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>%s</blockquote>" % render("\n".join(buf), img_prefix))
            continue

        # 表格
        if "|" in s and i + 1 < n and _TABLE_SEP.match(lines[i + 1].strip()):
            header = _cells(s)
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(_cells(lines[i]))
                i += 1
            out.append(_table(header, rows, img_prefix))
            continue

        # 列表
        if _UL.match(raw) or _OL.match(raw):
            ordered = bool(_OL.match(raw)) and not _UL.match(raw)
            rx = _OL if ordered else _UL
            items = []
            while i < n:
                mm = rx.match(lines[i])
                if not mm:
                    break
                text = mm.group(2).strip()
                i += 1
                # 缩进续行并入当前项
                while i < n and lines[i].startswith("  ") and lines[i].strip() and not rx.match(lines[i]):
                    text += " " + lines[i].strip()
                    i += 1
                items.append(text)
                # 列表项之间的空行：下一行仍是列表项则继续
                j = i
                while j < n and not lines[j].strip():
                    j += 1
                if j < n and rx.match(lines[j]):
                    i = j
            tag = "ol" if ordered else "ul"
            lis = "\n".join("<li>%s</li>" % _inline(t, img_prefix) for t in items)
            out.append("<%s>\n%s\n</%s>" % (tag, lis, tag))
            continue

        # 段落（遇到其它块级语法就断开）
        buf = [s]
        i += 1
        while i < n and lines[i].strip():
            t = lines[i].strip()
            if (
                t.startswith("#")
                or t.startswith(">")
                or t.startswith("```")
                or _DIRECTIVE.match(t)
                or _HR.match(t)
                or _UL.match(lines[i])
                or _OL.match(lines[i])
            ):
                break
            buf.append(t)
            i += 1
        para = " ".join(buf)
        m_img = _IMG_ONLY.match(para)
        if m_img:
            out.append(
                '<figure class="fig"><img src="%s" alt="%s" loading="lazy">%s</figure>'
                % (
                    escape(_resolve_src(m_img.group(2), img_prefix), quote=True),
                    escape(m_img.group(1), quote=True),
                    "<figcaption>%s</figcaption>" % escape(m_img.group(3)) if m_img.group(3) else "",
                )
            )
        else:
            out.append("<p>%s</p>" % _inline(para, img_prefix))

    return "\n".join(out)