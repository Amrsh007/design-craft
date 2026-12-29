#!/usr/bin/env python3
"""
The real sites page: every measured site in data/sites drawn as a specimen in its own measured design.

Each specimen uses the site's measured background, text and accent colours, its median corner radius,
its density and the name of its interface typeface, with its score on the points that could be checked
and a link to its report. Sites are grouped by sector, one band per sector. Above them, every measured
accent colour is placed on a hue wheel, and the best-scoring sites are listed as a ranked ledger.

The site's own typeface loads only if the visitor has it installed; otherwise the specimen falls back to a
generic face of the same kind, and the name is shown so nothing is implied.

    python3 scripts/sites_page.py          # writes showcase/sites.html
"""

from __future__ import annotations

import html
import math
import statistics
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dbkit import colors as C  # noqa: E402
from dbkit import db  # noqa: E402
from showcase_shell import render_shell  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "showcase" / "sites.html"
E = html.escape


def t(ar: str, en: str, tag: str = "span", cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-ar="{E(ar)}" data-en="{E(en)}">{E(en)}</{tag}>'


def _rgb(hex_value: str | None):
    parsed = C.parse(hex_value) if hex_value else None
    return parsed[0] if parsed else None


def _readable_on(bg_hex: str, preferred: str | None) -> tuple[str, bool]:
    """The site's text colour when it reaches 4.5:1 on its background, otherwise black or white."""
    bg = _rgb(bg_hex)
    pref = _rgb(preferred)
    if pref and C.contrast(pref, bg) >= 4.5:
        return preferred.upper(), False
    black, white = (17, 17, 17), (255, 255, 255)
    return ("#111111", True) if C.contrast(black, bg) >= C.contrast(white, bg) else ("#FFFFFF", True)


def _family_css(name: str | None, mono: bool) -> str:
    if not name:
        return "system-ui, sans-serif"
    generic = "ui-monospace, monospace" if mono else ("Georgia, serif" if any(w in name.lower() for w in ("serif", "garamond", "times", "georgia", "tiempos", "publico", "canela", "freight")) and "sans" not in name.lower() else "system-ui, sans-serif")
    return f"'{name}', {generic}"


def specimen_data(rec: dict) -> dict | None:
    m, s, d = rec["measurement"], rec["site"], rec["descriptors"]
    if not m:
        return None
    roles = m["color"]["roles"]
    bg = (roles.get("background") or {}).get("hex") or "#FFFFFF"
    if not _rgb(bg):
        bg = "#FFFFFF"
    measured_text = (roles.get("text") or {}).get("hex") if _rgb((roles.get("text") or {}).get("hex")) else None
    ink, ink_adjusted = _readable_on(bg, measured_text)
    ink_adjusted = ink_adjusted and measured_text is not None  # no note when the text colour was never measured
    accent = (roles.get("accent") or {}).get("hex") or d.get("accent_hex")
    accent_measured = bool(_rgb(accent))
    if not accent_measured:
        accent = ink
    accent_ink, _ = _readable_on(accent, "#FFFFFF")
    swatches = []
    for role in ("background", "surface", "text", "muted", "border", "accent", "success", "warning", "danger"):
        hexv = (roles.get(role) or {}).get("hex")
        if hexv and _rgb(hexv) and hexv.upper() not in swatches:
            swatches.append(hexv.upper())
    radius = 999 if d.get("pill") and d.get("median_radius_px", 0) > 14 else min(int(round(d.get("median_radius_px") or 0)), 24)
    text_contrast = round(C.contrast(_rgb(measured_text or ink), _rgb(bg)), 2)
    mono = bool(m["typography"].get("mono_family")) and m["typography"].get("ui_family") == m["typography"].get("mono_family")
    return {
        "id": s["id"], "name": s["name"], "url": s["url"], "sector": s["sector"], "domain": s["domain"],
        "bg": bg.upper(), "ink": ink, "ink_adjusted": ink_adjusted, "accent": accent.upper(), "accent_measured": accent_measured, "accent_ink": accent_ink,
        "swatches": swatches[:7], "radius": radius, "font": d.get("ui_family"), "arabic_font": d.get("arabic_family"),
        "font_css": _family_css(d.get("ui_family"), mono), "density": d.get("density") or "regular",
        "geometry": d.get("geometry") or "soft", "theme": d.get("default_theme") or "light",
        "score": rec["score"].get("percent_of_checked"), "text_contrast": text_contrast,
        "rationale_en": s["selection"]["rationale_en"], "rationale_ar": s["selection"]["rationale_ar"],
    }


DENSITY_PAD = {"compact": 12, "regular": 16, "airy": 22}
GEOM = {"sharp": ("حادة", "sharp corners"), "soft": ("ناعمة", "soft corners"), "rounded": ("مستديرة", "rounded"),
        "very-rounded": ("مستديرة جدًا", "very rounded")}
DENS = {"compact": ("مضغوطة", "compact"), "regular": ("متوسطة", "regular"), "airy": ("واسعة", "airy")}


def specimen(sp: dict, report_href: str = "intelligence/reports.html") -> str:
    style = (f"--s-bg:{sp['bg']};--s-ink:{sp['ink']};--s-accent:{sp['accent']};--s-accent-ink:{sp['accent_ink']};"
             f"--s-r:{sp['radius']}px;--s-pad:{DENSITY_PAD[sp['density']]}px;--s-font:{sp['font_css']}")
    chips = "".join(f'<i style="background:{h}" title="{h}"></i>' for h in sp["swatches"])
    font_line = E(sp["font"] or "system font")
    if sp["arabic_font"]:
        font_line += f" · {E(sp['arabic_font'])}"
    note = ""
    if sp["ink_adjusted"]:
        note = t(f"لون النص معدّل هنا؛ نسبة الموقع {sp['text_contrast']}:1",
                 f"Text colour adjusted here; the site's own ratio is {sp['text_contrast']}:1", "p", "spec-note")
    score = f"{sp['score']:.0f}%" if isinstance(sp["score"], (int, float)) else "—"
    g_ar, g_en = GEOM[sp["geometry"]]
    d_ar, d_en = DENS[sp["density"]]
    return f"""<article class="spec" id="site-{E(sp['id'])}" data-sector="{E(sp['sector'])}" style="{E(style)}">
  <div class="spec-face">
    <p class="spec-name">{E(sp['name'])}</p>
    <p class="spec-aa" aria-hidden="true">Aa</p>
    <span class="spec-btn" aria-hidden="true">{E(sp['domain'])}</span>
    <p class="spec-swatches" aria-hidden="true">{chips}</p>
  </div>
  <div class="spec-meta">
    <p class="spec-font" dir="ltr">{font_line}</p>
    <p>{t(f"{g_ar} · {d_ar}", f"{g_en} · {d_en}")} · <bdi dir="ltr" class="num">{score}</bdi> {t("من المفحوص", "of checked")}</p>
    {note}
    <p class="spec-links"><a href="{report_href}#{E(sp['id'])}">{t("التقرير", "Report")}</a> · <a href="{E(sp['url'])}" rel="noopener">{t("الموقع", "Site")}</a></p>
  </div>
</article>"""


CSS = """
  .sites-lead { max-inline-size: 62ch; color: var(--muted); }
  .spec { inline-size: 230px; flex: none; scroll-snap-align: start; display: grid; grid-template-rows: auto 1fr;
    border: 1px solid var(--line); border-radius: var(--r-inner, 10px); overflow: hidden; background: var(--surface); }
  .spec-face { aspect-ratio: 4 / 3; background: var(--s-bg); color: var(--s-ink); padding: var(--s-pad);
    display: grid; grid-template-rows: auto 1fr auto auto; gap: 6px; font-family: var(--s-font); }
  .spec-name { margin: 0; font-weight: 600; font-size: 15px; }
  .spec-aa { margin: 0; font-size: 46px; line-height: 1; letter-spacing: -0.02em; align-self: center; }
  .spec-btn { justify-self: start; font: 600 12px/1 var(--s-font); padding: 8px 12px; border-radius: var(--s-r);
    background: var(--s-accent); color: var(--s-accent-ink); }
  .spec-swatches { margin: 0; display: flex; gap: 0; block-size: 10px; border-radius: 2px; overflow: hidden;
    box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--s-ink) 22%, transparent); }
  .spec-swatches i { flex: 1; }
  .spec-meta { padding: 10px 12px 12px; font-size: 12.5px; color: var(--muted); display: grid; gap: 4px; }
  .spec-meta p { margin: 0; }
  .spec-font { color: var(--ink); font-weight: 600; }
  .spec-note { font-size: 11.5px; }
  .spec-links a { color: var(--accent-text, var(--accent)); }
  /* Sector registers: a narrow ruled label column, a strip of specimens beside it */
  .sector-reg { display: grid; grid-template-columns: 1fr 3fr; gap: 24px; padding-block: 26px;
    border-block-end: 1px solid var(--ink); }
  .sector-reg:first-of-type { border-block-start: 2px solid var(--ink); }
  .sector-reg h3 { margin: 0 0 6px; font-family: var(--font-display); font-size: 22px; }
  .sector-reg .reg-meta { margin: 0; color: var(--muted); font-size: 13px; }
  .reg-strip { display: flex; gap: 14px; overflow-x: auto; scroll-snap-type: x mandatory; padding-block-end: 8px; }
  @media (max-width: 760px) { .sector-reg { grid-template-columns: 1fr; } }
  /* Accent wheel and ledger side by side in a 2:3 split */
  .sites-top { display: grid; grid-template-columns: 2fr 3fr; gap: 32px; align-items: start; margin-block: 8px 28px; }
  .accent-wheel { inline-size: 100%; max-inline-size: 420px; block-size: auto; }
  .accent-wheel circle.dot { stroke: var(--bg); stroke-width: 1.5; }
  .ledger { list-style: none; margin: 0; padding: 0; counter-reset: rank; }
  .ledger li { counter-increment: rank; display: grid; grid-template-columns: 2.2em 1fr 10em; gap: 10px; align-items: center;
    padding-block: 7px; border-block-end: 1px solid var(--line); font-size: 14px; }
  .ledger li::before { content: counter(rank, decimal-leading-zero); color: var(--muted); font-variant-numeric: tabular-nums; }
  .ledger-score { display: grid; grid-template-columns: 3em 1fr; gap: 8px; align-items: center; font-size: 13px; }
  .ledger .bar { block-size: 6px; background: var(--line); border-radius: 3px; overflow: hidden; }
  .ledger .bar i { display: block; block-size: 100%; background: var(--accent); }
  .ledger small { color: var(--muted); }
  @media (max-width: 860px) { .sites-top { grid-template-columns: 1fr; } }
  .sites-band { display: flex; gap: 14px; overflow-x: auto; scroll-snap-type: x mandatory; padding-block: 6px 10px; }
"""


def accent_wheel(specs: list[dict]) -> str:
    """Every measured accent on a hue wheel: angle = OKLCH hue, distance from the centre = chroma."""
    size, cx, r_max = 400, 200, 180
    rings = "".join(f'<circle cx="{cx}" cy="{cx}" r="{r}" fill="none" stroke="var(--line)" stroke-width="1"/>' for r in (60, 120, 180))
    dots = []
    for sp in (s for s in specs if s["accent_measured"]):
        rgb = _rgb(sp["accent"])
        l, c, h = C.to_oklch(rgb)
        dist = min(c / 0.3, 1.0) * r_max
        x = cx + dist * math.cos(math.radians(h - 90))
        y = cx + dist * math.sin(math.radians(h - 90))
        dots.append(f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{sp["accent"]}"><title>{E(sp["name"])} {sp["accent"]}</title></circle>')
    label = f"Accent colours of {sum(1 for s in specs if s['accent_measured'])} measured sites placed by hue (angle) and chroma (distance from the centre)"
    return (f'<svg class="accent-wheel" viewBox="0 0 {size} {size}" role="img" aria-label="{E(label)}">{rings}'
            f'<line x1="{cx}" y1="20" x2="{cx}" y2="380" stroke="var(--line)"/><line x1="20" y1="{cx}" x2="380" y2="{cx}" stroke="var(--line)"/>'
            f'{"".join(dots)}</svg>')


def load_specs() -> list[dict]:
    return [sp for sp in (specimen_data(r) for r in db.full_records()) if sp]


def featured(specs: list[dict], n: int = 10) -> list[dict]:
    """The best-scoring site of each sector, best first."""
    best = {}
    for sp in specs:
        cur = best.get(sp["sector"])
        if cur is None or (sp["score"] or 0) > (cur["score"] or 0):
            best[sp["sector"]] = sp
    return sorted(best.values(), key=lambda sp: -(sp["score"] or 0))[:n]


def home_band(specs: list[dict]) -> str:
    """The band on the home page: one specimen per sector and a link to the full page."""
    cards = "\n".join(specimen(sp) for sp in featured(specs, 14))
    return f"""
    <section aria-labelledby="sitesHeading">
      <h2 class="section-title" id="sitesHeading">
        {t(f"{len(specs)} موقعًا حقيقيًا قسنا تصميمه", f"{len(specs)} real sites, measured")}
        <a class="count" href="sites.html">{t("كل المواقع ↗", "All sites ↗")}</a>
      </h2>
      <p class="sites-lead">{t("كل بطاقة مرسومة بألوان الموقع وزواياه وكثافته كما قيست من صفحاته أو حزمة نظامه، مع اسم خطه ونسبته من النقاط المفحوصة. هنا أفضل موقع في كل قطاع.", "Each specimen is drawn in the site's own colours, corner radius and density as measured from its pages or its design-system package, with the name of its typeface and its score on the points that could be checked. Shown here: the best site in each sector.")}</p>
      <div class="sites-band">{cards}</div>
    </section>"""


def render() -> str:
    specs = load_specs()
    sectors = {s["id"]: s for s in db.taxonomy()["sectors"]}
    by_sector = {}
    for sp in specs:
        by_sector.setdefault(sp["sector"], []).append(sp)
    bands = []
    for sid in sorted(by_sector, key=lambda k: -len(by_sector[k])):
        group = sorted(by_sector[sid], key=lambda sp: -(sp["score"] or 0))
        sec = sectors.get(sid, {"ar": sid, "en": sid})
        med = statistics.median(sp["text_contrast"] for sp in group)
        bands.append(f"""
    <section class="sector-reg registers" aria-labelledby="reg-{E(sid)}">
      <div>
        <h3 id="reg-{E(sid)}">{t(sec['ar'], sec['en'])}</h3>
        <p class="reg-meta">{t(f"{len(group)} مواقع مقيسة · وسيط تباين النص {med:.1f}:1", f"{len(group)} measured · median text contrast {med:.1f}:1")}</p>
      </div>
      <div class="reg-strip">{"".join(specimen(sp) for sp in group)}</div>
    </section>""")
    ranked = sorted((sp for sp in specs if isinstance(sp["score"], (int, float))), key=lambda sp: -sp["score"])[:12]
    ledger = "".join(
        f'<li><span><a href="#site-{E(sp["id"])}">{E(sp["name"])}</a> <small>{t(sectors.get(sp["sector"], {}).get("ar", sp["sector"]), sectors.get(sp["sector"], {}).get("en", sp["sector"]))}</small></span>'
        f'<span class="ledger-score"><bdi dir="ltr" class="num">{sp["score"]:.0f}%</bdi><span class="bar"><i style="inline-size:{sp["score"]:.0f}%"></i></span></span></li>'
        for sp in ranked)
    families = {}
    for sp in (s for s in specs if s["accent_measured"]):
        fam = C.hue_family(_rgb(sp["accent"]))
        families[fam] = families.get(fam, 0) + 1
    top_fam = sorted(families.items(), key=lambda kv: -kv[1])[:3]
    fam_en = ", ".join(f"{k} ({v})" for k, v in top_fam)
    body = f"""
    <section aria-labelledby="sites-top-h">
      <h2 class="section-title" id="sites-top-h">{t("الألوان والترتيب", "Colours and ranking")}</h2>
      <div class="sites-top">
        <figure style="margin:0">{accent_wheel(specs)}
          <figcaption class="sites-lead">{t(f"لون التمييز لكل موقع: الزاوية هي الصبغة والبعد عن المركز هو التشبع. الأكثر شيوعًا: {fam_en}.", f"Each site's accent: the angle is its hue, the distance from the centre its chroma. Most common: {fam_en}.")}</figcaption>
        </figure>
        <div>
          <p class="sites-lead">{t("أعلى المواقع نسبة من النقاط التي أمكن فحصها (الألوان، الخط، الشبكة، الحركة، إمكانية الوصول). النسبة من المفحوص فقط، لا من كل شيء.", "The highest share of the points that could be checked (colour, type, grid, motion, accessibility). The share is of what was checked, not of everything.")}</p>
          <ol class="ledger">{ledger}</ol>
        </div>
      </div>
    </section>
    <section aria-labelledby="sites-all-h">
      <h2 class="section-title" id="sites-all-h">{t("حسب القطاع", "By sector")}<span class="count"><bdi dir="ltr">{len(specs)}</bdi></span></h2>
      <p class="sites-lead">{t("يُعرض خط الموقع فقط إن كان مثبتًا على جهازك؛ وإلا يظهر خط عام من النوع نفسه، واسم الخط مكتوب تحت البطاقة.", "A site's own typeface shows only if it is installed on your device; otherwise a generic face of the same kind stands in, and the name is written under the specimen.")}</p>
      {"".join(bands)}
    </section>"""
    return render_shell(
        title_ar="المواقع الحقيقية",
        title_en="Real sites",
        desc_ar=f"{len(specs)} موقعًا حقيقيًا في {len(by_sector)} قطاعًا، كل واحد مرسوم بتصميمه المقيس: الألوان والزوايا والكثافة والخط، مع نسبته وتقريره.",
        desc_en=f"{len(specs)} real sites in {len(by_sector)} sectors, each drawn in its measured design: colours, corners, density and typeface, with its score and report.",
        active_slug="sites",
        body_html=body,
        default_lang="en",
        eyebrow_ar=f"المواقع الحقيقية · {len(specs)} موقعًا مقيسًا",
        eyebrow_en=f"REAL SITES · {len(specs)} MEASURED",
        extra_css=CSS,
    )


def generate(path: Path = OUT) -> int:
    path.write_text(render(), encoding="utf-8", newline="\n")
    return len(load_specs())


if __name__ == "__main__":
    print(f"{generate()} sites in {OUT}")
