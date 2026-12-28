#!/usr/bin/env python3
"""Optional local screenshot and computed-style capture for one site in the database.

    python3 scripts/capture_site.py nhs                      # desktop, light
    python3 scripts/capture_site.py nhs --device mobile --theme dark
    python3 scripts/capture_site.py --check                  # is Playwright available?

Needs Playwright, which is NOT a dependency of design-craft:
    pip install playwright && python -m playwright install chromium

Rules this script keeps:
- Reads robots.txt first and stops if the page is disallowed for a generic agent or robots.txt
  can't be read. No log-ins, no cookie walls clicked, no CAPTCHA, no retry loops.
- One page per run, one request burst, a plain identifying user agent.
- Writes only to local-captures/ (ignored by git). Screenshots of other people's sites are
  never committed; the JSON entry follows data/schema/capture.schema.json.
- `computed` holds numbers read from the rendered page (body font size, root colours, radius
  of the first buttons), labelled Measured, for comparison with the package measurements.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
import urllib.parse
import urllib.robotparser
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from dbkit import db  # noqa: E402
from dbkit.paths import ROOT, SCHEMA  # noqa: E402
from dbkit.schema import check  # noqa: E402

OUT = ROOT / "local-captures"
AGENT = "design-craft-capture/1.0 (+https://github.com/Amrsh007/design-craft)"
VIEWPORTS = {"mobile": (390, 844), "tablet": (820, 1180), "desktop": (1440, 900), "tv": (1920, 1080)}
COMPUTE_JS = """() => {
  const cs = (el) => el ? getComputedStyle(el) : null;
  const body = cs(document.body);
  const btns = [...document.querySelectorAll('button, a[role=button], .button, .btn')].slice(0, 5).map(cs);
  return {
    body_font_size: body && body.fontSize, body_font_family: body && body.fontFamily,
    body_color: body && body.color, body_background: body && body.backgroundColor,
    line_height: body && body.lineHeight, dir: document.documentElement.dir || null,
    lang: document.documentElement.lang || null,
    button_radius: btns.map(b => b.borderRadius), button_font_size: btns.map(b => b.fontSize),
  };
}"""


def robots_allows(url: str) -> bool:
    parts = urllib.parse.urlsplit(url)
    rp = urllib.robotparser.RobotFileParser(f"{parts.scheme}://{parts.netloc}/robots.txt")
    try:
        rp.read()
    except OSError:
        return False
    return rp.can_fetch(AGENT, url) and rp.can_fetch("*", url)


def playwright_available() -> bool:
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        return False
    return True


def capture(site_id: str, device: str = "desktop", theme: str = "light") -> dict:
    site = next((s for s in db.load_sites() if s["id"] == site_id), None)
    if site is None:
        raise ValueError(f"No site {site_id!r} in data/sites")
    url = site["url"]
    if not robots_allows(url):
        raise PermissionError(f"robots.txt does not allow {url} (or could not be read); nothing captured")
    from playwright.sync_api import sync_playwright

    width, height = VIEWPORTS[device]
    folder = OUT / site_id
    folder.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    shot = folder / f"{device}-{theme}-{stamp}.png"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, color_scheme=theme, user_agent=AGENT)
        page.goto(url, wait_until="load", timeout=45000)
        page.screenshot(path=str(shot))
        computed = page.evaluate(COMPUTE_JS)
        browser.close()
    entry = {
        "site_id": site_id, "url": url, "viewport": {"width": width, "height": height},
        "captured_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "page_type": "home", "device": device, "theme": theme, "components": [],
        "file": shot.relative_to(ROOT).as_posix(), "robots_allowed": True,
        "computed": {"confidence": "Measured", **computed},
    }
    schema = json.loads((SCHEMA / "capture.schema.json").read_text(encoding="utf-8"))
    errors = check(entry, schema)
    if errors:
        raise ValueError("; ".join(errors))
    (shot.with_suffix(".json")).write_text(json.dumps(entry, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return entry


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("site", nargs="?", help="Site id from data/sites")
    ap.add_argument("--device", choices=sorted(VIEWPORTS), default="desktop")
    ap.add_argument("--theme", choices=["light", "dark"], default="light")
    ap.add_argument("--check", action="store_true", help="Only report whether Playwright is installed")
    args = ap.parse_args(argv)
    ok = playwright_available()
    if args.check or not args.site:
        print("Playwright: " + ("available" if ok else "not installed (optional): pip install playwright && "
                                "python -m playwright install chromium"))
        return 0 if ok or args.check else 3
    if not ok:
        print("Playwright is not installed. It is optional: pip install playwright && "
              "python -m playwright install chromium", file=sys.stderr)
        return 3
    try:
        entry = capture(args.site, args.device, args.theme)
    except (ValueError, PermissionError) as err:
        print(err, file=sys.stderr)
        return 2
    print(json.dumps(entry, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
