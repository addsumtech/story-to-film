#!/usr/bin/env python3
"""Pack the director notes into one offline reader. No build or network dependencies."""
from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
LIB = SKILL / "references" / "directors"
VIEW = SKILL / "assets" / "directors.html.in"
CATEGORIES = [
    ("proof", "产品演示"), ("signal", "判断依据"), ("material", "形态与质感"),
    ("type", "文字与声音"), ("motion", "动作衔接"), ("space", "空间穿越"),
    ("time", "时间跳跃"), ("story", "叙事悬念"), ("after", "结果与反应"), ("place", "城市与空间"),
]
EXTRAS = [("response", "画师与画中人"), ("community", "社区实验"), ("history", "历史试镜"),
          ("trial", "叙事试镜"), ("sources", "选片说明")]


def inline(text):
    def link(match):
        title, href = match.groups()
        if href.startswith("https://"):
            return f'<a target="_blank" rel="noopener noreferrer" href="{href}">{title} ↗</a>'
        section = href.split(".md")[0]
        if section in dict(CATEGORIES) and re.match(r"^\d{2} ", title):
            return f'<a href="#n{title[:2]}">{title}</a>'
        if section in dict(CATEGORIES + EXTRAS) or section == "index":
            return f'<a href="#{section}">{title}</a>'
        return title

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, html.escape(text))
    return re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)


def blocks(markdown):
    # Notes use a small subset of Markdown. Keep the full raw text out of executable code.
    for block in markdown.strip().split("\n\n"):
        if not block or block.startswith("[返回导演参考库]"):
            continue
        if block.startswith("|"):
            yield '<div class="table"><table>'
            for i, row in enumerate(block.splitlines()):
                if row.startswith("|---"):
                    continue
                tag = "th" if i == 0 else "td"
                yield "<tr>" + "".join(f"<{tag}>{inline(c.strip())}</{tag}>" for c in row.strip("|").split("|")) + "</tr>"
            yield "</table></div>"
        elif block.startswith("#"):
            yield f'<h3>{inline(block.lstrip("# "))}</h3>'
        elif block.startswith("- "):
            yield "<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in block.splitlines()) + "</ul>"
        elif block.startswith("[") or block.startswith("来自 ["):
            yield f'<div class="links">{inline(block)}</div>'
        else:
            yield f"<p>{inline(block)}</p>"


def page(slug, label):
    raw = (LIB / f"{slug}.md").read_text(encoding="utf-8")
    kind = "film" if slug in dict(CATEGORIES) else slug
    parts = re.split(r"^##{1,2} (?=(?:C)?\d{2}　)", raw, flags=re.M)
    title, _, intro = parts[0].partition("\n")
    yield f'<section id="{slug}" data-kind="{kind}"><header><small>{label}</small>'
    yield f'<h2>{inline(title.lstrip("# "))}</h2>'
    if kind == "community":
        intro = intro.split("\n## ")[0]
    yield "".join(blocks(intro)) + "</header>"
    for item in parts[1:]:
        heading, _, body = item.partition("\n")
        number, title = heading.split("　", 1)
        subtitle = ""
        if kind == "film":
            subtitle, _, body = body.strip().partition("\n\n")
            subtitle = inline(subtitle.strip("*"))
        else:
            body = body.split("\n## ")[0]
        yield f'<details id="n{number}"><summary><span class="num">{number}</span>'
        yield f'<span class="title">{inline(title)}<em>{subtitle}</em></span></summary>'
        yield '<div class="body">' + "".join(blocks(body)) + "</div></details>"
    yield "</section>"


def build():
    items = [("index", "全部 50 支"), *CATEGORIES, *EXTRAS]
    nav = "".join(f'<a href="#{slug}">{label}</a>' for slug, label in items)
    content = "".join(chunk for slug, label in items[1:] for chunk in page(slug, label))
    return VIEW.read_text(encoding="utf-8").replace("<!--nav-->", nav).replace("<!--notes-->", content)


def main():
    parser = argparse.ArgumentParser(description="把随包导演笔记打包成可搜索的离线 HTML。")
    parser.add_argument("--out", required=True, type=Path, help="新建的 .html 文件")
    args = parser.parse_args()
    if args.out.suffix.lower() != ".html":
        parser.error("请选择 .html 文件")
    result = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with args.out.open("x", encoding="utf-8") as f:
            f.write(result)
    except FileExistsError:
        parser.error("文件已存在，请另选输出文件名")
    print(args.out.resolve())


if __name__ == "__main__":
    main()
