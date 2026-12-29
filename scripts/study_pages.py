#!/usr/bin/env python3
"""
Build the colour study (docs/study/*.md, in Arabic) into showcase pages: one page per chapter and an index.

  python3 scripts/study_pages.py            # writes showcase/study/

The chapters are the research behind the palettes (data/heritage-palettes.json, `study` field) and
references/17-18. A small Markdown subset is converted here (headings, paragraphs, lists, tables,
bold, code, links) so the build needs no extra package.
"""

from __future__ import annotations

import html
import re
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from showcase_shell import render_shell  # noqa: E402

ROOT = SCRIPT_DIR.parent
STUDY = ROOT / "docs" / "study"
OUT = ROOT / "showcase" / "study"
E = html.escape


def inline(text: str) -> str:
    out, i = [], 0
    for m in re.finditer(r"`([^`]+)`|\*\*([^*]+)\*\*|\[([^\]]+)\]\((https?://[^)\s]+)\)", text):
        out.append(E(text[i:m.start()]))
        if m.group(1) is not None:
            out.append(f'<code dir="ltr">{E(m.group(1))}</code>')
        elif m.group(2) is not None:
            out.append(f"<strong>{E(m.group(2))}</strong>")
        else:
            out.append(f'<a href="{E(m.group(4))}" rel="noopener">{E(m.group(3))}</a>')
        i = m.end()
    out.append(E(text[i:]))
    return "".join(out)


def md_to_html(md: str) -> tuple[str, str]:
    """(chapter title, body HTML). The first level-2 heading is the title."""
    lines = md.splitlines()
    title, body, para, i = "", [], [], 0

    def flush():
        if para:
            body.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            flush()
            i += 1
            continue
        m = re.match(r"^(#{2,4})\s+(.*)$", line)
        if m:
            flush()
            level = len(m.group(1))
            if level == 2 and not title:
                title = m.group(2).strip()
            else:
                body.append(f"<h{level - 1}>{inline(m.group(2).strip())}</h{level - 1}>")  # the hero holds the h1
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            flush()
            cells = lambda row: [c.strip() for c in row.strip().strip("|").split("|")]  # noqa: E731
            head = cells(line)
            rows = []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            thead = "".join(f'<th scope="col">{inline(c)}</th>' for c in head)
            tbody = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            body.append(f'<div class="table-wrap"><table class="index-table"><thead><tr>{thead}</tr></thead>'
                        f"<tbody>{tbody}</tbody></table></div>")
            continue
        m = re.match(r"^\s*(?:[-*]|(\d+)\.)\s+(.*)$", line)
        if m:
            flush()
            tag = "ol" if m.group(1) else "ul"
            items = []
            while i < len(lines):
                mm = re.match(r"^\s*(?:[-*]|\d+\.)\s+(.*)$", lines[i])
                if not mm:
                    break
                items.append(f"<li>{inline(mm.group(1).strip())}</li>")
                i += 1
            body.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue
        para.append(line.strip())
        i += 1
    flush()
    return title, "\n".join(body)


STUDY_CSS = """
.study { max-inline-size: 72ch; margin-block: 24px 48px; font-size: 17px; line-height: 1.85; }
.study h2 { margin-block: 36px 10px; font-size: 26px; }
.study h3 { margin-block: 24px 8px; font-size: 20px; }
.study p, .study ul, .study ol { margin-block: 0 14px; }
.study li { margin-block-end: 6px; }
.study .table-wrap { margin-block: 12px 22px; font-size: 14.5px; line-height: 1.6; }
.study a { color: var(--accent-text); text-underline-offset: 3px; }
.study-nav { display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  border-block-start: 1px solid var(--line); padding-block: 18px; }
.study-nav a { display: inline-flex; align-items: center; min-height: 44px; color: var(--accent-text); font-weight: 600; }
.study-toc { counter-reset: ch; list-style: none; padding: 0; margin-block: 24px 48px; border-block-end: 1px solid var(--line); }
.study-toc li { display: grid; grid-template-columns: 3.5rem minmax(0, 1fr); align-items: baseline;
  border-block-start: 1px solid var(--line); padding-block: 14px; }
.study-toc li::before { counter-increment: ch; content: counter(ch, arabic-indic);
  font-family: var(--font-display); font-size: 30px; color: var(--accent-text); }
.study-toc a { display: inline-flex; align-items: center; min-height: 44px; font-family: var(--font-display);
  font-size: 22px; color: var(--ink); text-decoration: none; }
"""

NOTE_EN = "The study is written in Arabic."


def chapters() -> list[tuple[Path, str, str]]:
    out = []
    for path in sorted(STUDY.glob("s[0-9][0-9]-*.md")):
        title, body = md_to_html(path.read_text(encoding="utf-8"))
        out.append((path, title or path.stem, body))
    return out


def generate(out_dir: Path = OUT) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    chs = chapters()
    for n, (path, title, body) in enumerate(chs):
        prev_link = (f'<a href="{chs[n - 1][0].stem}.html">السابق: {E(chs[n - 1][1])}</a>' if n else "<span></span>")
        next_link = (f'<a href="{chs[n + 1][0].stem}.html">التالي: {E(chs[n + 1][1])}</a>' if n + 1 < len(chs) else "<span></span>")
        page = render_shell(
            title_ar=title, title_en=title, desc_ar=f"فصل من دراسة اللون التي بُنيت عليها اللوحات ({path.stem}).",
            desc_en=f"A chapter of the colour study behind the palettes ({path.stem}). {NOTE_EN}",
            active_slug="palettes", root_prefix="../", default_lang="ar", extra_css=STUDY_CSS,
            body_html=(f'<article class="study" lang="ar" dir="rtl">{body}</article>'
                       f'<nav class="study-nav" lang="ar" dir="rtl" aria-label="فصول الدراسة">{prev_link}'
                       f'<a href="index.html">كل الفصول</a>{next_link}</nav>'),
        )
        (out_dir / f"{path.stem}.html").write_text(page, encoding="utf-8", newline="\n")
    toc = "".join(f'<li><a href="{p.stem}.html">{E(t)}</a></li>' for p, t, _ in chs)
    index = render_shell(
        title_ar="دراسة اللون", title_en="The colour study",
        desc_ar=f"{len(chs)} فصلاً: الطبيعة، النفس، والعصور والأماكن من الكهوف إلى الشاشة، ثم اللون في الواجهات والخط والأيقونات. منها جاءت اللوحات وقواعد التخطيط.",
        desc_en=f"{len(chs)} chapters: nature, psychology, eras and places from the caves to the screen, then colour in interfaces, type and icons. The palettes and layout rules come from here. {NOTE_EN}",
        active_slug="palettes", root_prefix="../", default_lang="ar", extra_css=STUDY_CSS,
        body_html=f'<ol class="study-toc" lang="ar" dir="rtl">{toc}</ol>',
    )
    (out_dir / "index.html").write_text(index, encoding="utf-8", newline="\n")
    return len(chs)


if __name__ == "__main__":
    print(f"Wrote {generate()} study chapters to {OUT}")
