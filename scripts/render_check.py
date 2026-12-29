#!/usr/bin/env python3
"""
Optional post-render check in a real browser (Playwright). validate_ui.py reads source files; this
script opens the rendered page and measures what the source cannot show:

  - horizontal scroll at each width (375px by default catches most phone overflow bugs)
  - contrast of the text people actually see, against the background actually behind it,
    in the light and dark theme
  - rendered size of buttons, links and fields (24px floor, 44px target)
  - a full-page screenshot per width and theme, for a quick look

Playwright is NOT a dependency of design-craft. Install it only where you want this check:
  pip install playwright && python3 -m playwright install chromium

Usage:
  python3 render_check.py page.html
  python3 render_check.py https://example.com --widths 375,1280 --themes light,dark --shots out/
  python3 render_check.py page.html --format json

Dark theme is applied two ways at once: the prefers-color-scheme media feature and a
data-theme="dark" attribute on <html>, which is how the design-craft pages switch.
Exit codes: 0 clean, 1 findings at FAIL level, 3 Playwright missing, 4 Playwright installed but no browser
it can start (one line on stderr says how to install one).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

NO_BROWSER_EXIT = 4
NO_BROWSER_HELP = ("render_check: no browser is available to Playwright; install one with "
                   "`python3 -m playwright install chromium` (on Linux add --with-deps if system libraries are missing)")

MEASURE_JS = r"""
(() => {
  const out = { scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth,
                overflow: [], contrast: [], targets: [] };
  const parse = (c) => {
    const m = c && c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const lum = (c) => {
    const ch = [c.r, c.g, c.b].map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
  };
  const over = (top, under) => ({ r: top.r * top.a + under.r * (1 - top.a), g: top.g * top.a + under.g * (1 - top.a),
                                  b: top.b * top.a + under.b * (1 - top.a), a: 1 });
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const label = (el) => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    if (el.classList.length) s += '.' + Array.from(el.classList).slice(0, 2).join('.');
    return s;
  };
  const visible = (el) => {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0;
  };
  // Background actually behind an element: walk up, blending translucent layers; give up on images.
  const background = (el) => {
    const layers = [];
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') return null;
      const c = parse(cs.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; }
    }
    let base = { r: 255, g: 255, b: 255, a: 1 };
    for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base);
    return base;
  };

  const vw = window.innerWidth;
  if (out.scrollWidth > vw + 1) {
    document.querySelectorAll('body *').forEach(el => {
      if (!visible(el)) return;
      const r = el.getBoundingClientRect();
      if (r.right > vw + 1 || r.left < -1) {
        const parent = el.parentElement && el.parentElement.getBoundingClientRect();
        if (!parent || parent.right <= vw + 1) out.overflow.push(label(el) + ' (' + Math.round(r.width) + 'px wide)');
      }
    });
    out.overflow = out.overflow.slice(0, 8);
  }

  const seen = new Set();
  document.querySelectorAll('body *').forEach(el => {
    const own = Array.from(el.childNodes).some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own || !visible(el) || el.closest('[aria-hidden="true"]')) return;
    const cs = getComputedStyle(el);
    const fg = parse(cs.color), bg = background(el);
    if (!fg || !bg) return;
    const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700;
    const large = size >= 24 || (bold && size >= 18.66);
    const r = ratio(over(fg, bg), bg), min = large ? 3 : 4.5;
    const key = cs.color + '|' + JSON.stringify(bg) + '|' + min;
    if (r < min && !seen.has(key)) {
      seen.add(key);
      out.contrast.push({ el: label(el), text: el.textContent.trim().slice(0, 40), ratio: Math.round(r * 100) / 100, min });
    }
  });

  document.querySelectorAll('button, a[href], input:not([type=hidden]), select, textarea, summary, [role=button], [role=tab]').forEach(el => {
    if (!visible(el)) return;
    if (el.tagName === 'A' && el.closest('p, li') && getComputedStyle(el).display === 'inline') return; // links in a sentence
    if (el.type === 'checkbox' || el.type === 'radio') return;
    const r = el.getBoundingClientRect();
    const s = Math.min(r.width, r.height);
    if (s < 44) out.targets.push({ el: label(el), w: Math.round(r.width), h: Math.round(r.height), level: s < 24 ? 'FAIL' : 'WARN' });
  });
  out.targets = out.targets.slice(0, 12);
  return out;
})()
"""


def launch(p):
    """Start Chromium, or exit with NO_BROWSER_EXIT and one line of help when no browser can start."""
    from playwright.sync_api import Error as PlaywrightError
    try:
        return p.chromium.launch()
    except PlaywrightError:
        print(NO_BROWSER_HELP, file=sys.stderr)
        sys.exit(NO_BROWSER_EXIT)


def run(target: str, widths: list[int], themes: list[str], shots: Path | None) -> list[dict]:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright is not installed. It is optional; to use this check run:\n"
              "  pip install playwright && python3 -m playwright install chromium", file=sys.stderr)
        sys.exit(3)

    url = target if target.startswith(("http://", "https://", "file://")) else Path(target).resolve().as_uri()
    results = []
    with sync_playwright() as p:
        browser = launch(p)
        for theme in themes:
            for width in widths:
                page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme=theme,
                                        reduced_motion="reduce")
                page.goto(url, wait_until="networkidle")
                if theme == "dark":
                    page.evaluate("document.documentElement.setAttribute('data-theme', 'dark')")
                else:
                    page.evaluate("document.documentElement.removeAttribute('data-theme')")
                page.wait_for_timeout(150)
                data = page.evaluate(MEASURE_JS)
                if shots:
                    shots.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(shots / f"{Path(target).stem or 'page'}-{width}-{theme}.png"), full_page=True)
                page.close()
                findings = []
                if data["scrollWidth"] > data["innerWidth"] + 1:
                    findings.append({"level": "FAIL", "check": "Horizontal scroll",
                                     "detail": f"page is {data['scrollWidth']}px in a {data['innerWidth']}px viewport; "
                                               f"widest: {', '.join(data['overflow'][:4]) or 'not found'}"})
                for c in data["contrast"][:8]:
                    findings.append({"level": "FAIL", "check": "Rendered contrast",
                                     "detail": f"{c['el']} \"{c['text']}\" = {c['ratio']}:1 (needs {c['min']}:1)"})
                for t in data["targets"]:
                    findings.append({"level": t["level"], "check": "Rendered tap target",
                                     "detail": f"{t['el']} is {t['w']}x{t['h']}px"})
                results.append({"width": width, "theme": theme, "findings": findings})
        browser.close()
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Optional rendered-page check with Playwright")
    ap.add_argument("target", help="HTML file or URL")
    ap.add_argument("--widths", default="375,768,1280", help="Comma-separated viewport widths")
    ap.add_argument("--themes", default="light,dark", help="light, dark or both")
    ap.add_argument("--shots", help="Folder for full-page screenshots")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args()

    widths = [int(w) for w in args.widths.split(",") if w.strip()]
    themes = [t.strip() for t in args.themes.split(",") if t.strip() in ("light", "dark")]
    results = run(args.target, widths, themes, Path(args.shots) if args.shots else None)
    fails = sum(1 for r in results for f in r["findings"] if f["level"] == "FAIL")
    if args.format == "json":
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            head = f"{args.target} @ {r['width']}px, {r['theme']}"
            if not r["findings"]:
                print(f"[OK] {head}")
                continue
            print(f"\n=== {head} ===")
            for f in r["findings"]:
                print(f"  [{f['level']:4s}] {f['check']}: {f['detail']}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
