"""Score a site out of 100 with the weights from the research brief, using only what was measured.

Criteria that need a live page and a person to judge (visual quality, UX and navigation, performance)
are left Unavailable instead of being guessed. Each criterion reports the points it could check
(`checked`), the points earned (`score`) and why, so a partial score never reads as a full one.
"""

from __future__ import annotations

WEIGHTS = {
    "visual": 15, "layout": 12, "color": 10, "typography": 10, "ux_navigation": 12, "components": 10,
    "responsive": 8, "accessibility": 8, "motion": 5, "information_architecture": 5, "performance": 5,
}
NEEDS_LIVE_REVIEW = {
    "visual": "Needs a person to judge the rendered pages; not measurable from tokens.",
    "ux_navigation": "Needs task testing on the live site.",
    "performance": "Needs a live page load (lab or field data); the site was not loaded in a browser.",
}
GROUPS = {
    "design": ["color", "typography", "layout", "components", "visual"],
    "ux": ["ux_navigation", "information_architecture"],
    "technical": ["responsive", "motion", "performance"],
    "accessibility": ["accessibility"],
}


class _Tally:
    def __init__(self, weight: int):
        self.weight, self.parts = weight, []  # (points, max, note)

    def add(self, ok: float, max_pts: float, note: str) -> None:
        self.parts.append((max(0.0, min(1.0, ok)) * max_pts, max_pts, note))

    def result(self) -> dict:
        checked = sum(m for _, m, _ in self.parts)
        if not checked:
            return {"weight": self.weight, "score": None, "checked": 0, "confidence": "Unavailable",
                    "notes": ["Nothing to check in the recorded data."]}
        raw = sum(p for p, _, _ in self.parts)
        scale = self.weight / sum(m for _, m, _ in self.parts) if checked > self.weight else 1
        return {"weight": self.weight, "score": round(raw * scale, 1), "checked": round(checked * scale, 1),
                "confidence": "Measured", "notes": [n for _, _, n in self.parts]}


def _ratio_band(r: float | None) -> float:
    if r is None:
        return 0.0
    return 1.0 if 1.067 <= r <= 1.5 else 0.5


def score_measurement(m: dict, page: dict | None = None) -> dict:
    c, t, sig = m["color"], m["typography"], m.get("signals", {})
    has_css = any(
        f.endswith((".css", ".scss", ".less")) or ".css?" in f or s.get("kind") == "live-css"
        for s in m["sources"]
        for f in s["files"]
    )
    out: dict[str, dict] = {}

    col = _Tally(WEIGHTS["color"])
    tc = c["contrast"].get("text_on_background")
    if tc:
        col.add(1 if tc["ratio"] >= 7 else 0.8 if tc["ratio"] >= 4.5 else 0.3 if tc["ratio"] >= 3 else 0, 4,
                f"Body text on background {tc['ratio']}:1 ({tc['wcag']})")
    mc = c["contrast"].get("muted_on_background")
    if mc:
        col.add(1 if mc["ratio"] >= 4.5 else 0.4 if mc["ratio"] >= 3 else 0, 2, f"Secondary text {mc['ratio']}:1")
    ac = c["contrast"].get("accent_on_background")
    if ac:
        col.add(1 if ac["ratio"] >= 3 else 0, 1, f"Accent {ac['ratio']}:1 against the background")
    if c["unique"]:
        col.add(len(c["semantic_present"]) / 4, 2, f"Status colours named: {', '.join(c['semantic_present']) or 'none'}")
        col.add(1 if c["dark_theme_tokens"] else 0, 1, "Dark theme tokens present" if c["dark_theme_tokens"] else "No dark theme tokens in the measured files")
    out["color"] = col.result()

    ty = _Tally(WEIGHTS["typography"])
    if t["families"]:
        ty.add(1 if t.get("ui_family") else 0.5, 1, f"Interface family: {t.get('ui_family') or 'generic only'}")
    if t["sizes_px"]:
        ty.add(min(1, t["size_count"] / 6), 2, f"{t['size_count']} type sizes")
        ty.add(_ratio_band(t["scale_ratio"]), 2, f"Median step between sizes {t['scale_ratio']}")
        body = t["body_px_nearest_16"]
        ty.add(1 if body and 15 <= body <= 18 else 0.5, 2, f"Body size nearest 16px: {body}")
    if t["weights"]:
        ty.add(min(1, len(t["weights"]) / 3), 1, f"Weights {t['weights']}")
    if t["line_heights"]:
        ty.add(1, 2, f"{len(t['line_heights'])} line-height values")
    out["typography"] = ty.result()

    lay = _Tally(WEIGHTS["layout"])
    sp = m["spacing"]
    if sp["values_px"]:
        lay.add(1 if sp["base_px"] else 0.3, 4, f"Spacing base {sp['base_px'] or 'none found'}")
        lay.add((sp["on_4px_grid_pct"] or 0) / 100, 4, f"{sp['on_4px_grid_pct']}% of spacing values on a 4px grid")
        lay.add(min(1, len(sp["values_px"]) / 8), 2, f"{len(sp['values_px'])} spacing steps")
    bps = m["breakpoints_px"] or m.get("media_query_widths_px", [])
    if bps:
        lay.add(min(1, len(bps) / 3), 2, f"{len(bps)} layout breakpoints")
    out["layout"] = lay.result()

    comp = _Tally(WEIGHTS["components"])
    if m["radius"]["values_px"] or m["radius"]["pill"]:
        comp.add(min(1, (len(m["radius"]["values_px"]) + m["radius"]["pill"]) / 3), 3, f"{len(m['radius']['values_px'])} radius steps")
    if m["shadow"]["count"]:
        comp.add(min(1, m["shadow"]["count"] / 2), 3, f"{m['shadow']['count']} shadow or elevation values")
    if m.get("border_widths_px"):
        comp.add(1, 2, f"Border widths {m['border_widths_px']}")
    if m.get("z_index"):
        comp.add(1, 2, f"{len(m['z_index'])} stacking layers named")
    res = comp.result()
    res["notes"].append("Foundations only: components themselves were not inspected.")
    out["components"] = res

    resp = _Tally(WEIGHTS["responsive"])
    if bps:
        resp.add(min(1, len(bps) / 3), 4, f"Breakpoints {bps[:6]}")
    if has_css:
        resp.add(1 if sig.get("fluid_type_clamp") else 0, 2, "Fluid sizes with clamp()" if sig.get("fluid_type_clamp") else "No clamp() in the measured CSS")
        resp.add(1 if sig.get("logical_properties") else 0, 2, "Logical properties (RTL-ready)" if sig.get("logical_properties") else "No logical properties in the measured CSS")
    out["responsive"] = resp.result()

    a11y = _Tally(WEIGHTS["accessibility"])
    if tc:
        a11y.add(1 if tc["ratio"] >= 4.5 else 0, 3, f"Text contrast {tc['wcag']}")
    if has_css:
        a11y.add(1 if sig.get("focus_visible") else 0, 2, ":focus-visible styles" if sig.get("focus_visible") else "No :focus-visible in the measured CSS")
        a11y.add(1 if sig.get("reduced_motion") else 0, 2, "Honours reduced motion" if sig.get("reduced_motion") else "No reduced-motion query in the measured CSS")
        a11y.add(1 if sig.get("high_contrast") else 0, 1, "High-contrast or forced-colours support" if sig.get("high_contrast") else "No forced-colours rules in the measured CSS")
    out["accessibility"] = a11y.result()

    mo = _Tally(WEIGHTS["motion"])
    mot = m["motion"]
    if mot["durations_ms"] or mot["easings"]:
        mo.add(min(1, len(mot["durations_ms"]) / 3), 2, f"Durations {mot['durations_ms'][:6]} ms")
        mo.add(min(1, len(mot["easings"]) / 2), 2, f"{len(mot['easings'])} easing curves")
        if has_css:
            mo.add(1 if sig.get("reduced_motion") else 0, 1, "Reduced-motion alternative")
    out["motion"] = mo.result()

    if page and page.get("status") == "ok":
        out["information_architecture"] = score_page(page)["criteria"]["information_architecture"]
    else:
        out["information_architecture"] = _unavailable("information_architecture", "Home page structure was not read for this site.")
    for key, why in NEEDS_LIVE_REVIEW.items():
        out[key] = _unavailable(key, why)
    return _wrap(out)


def _unavailable(key: str, why: str) -> dict:
    return {"weight": WEIGHTS[key], "score": None, "checked": 0, "confidence": "Unavailable", "notes": [why]}


def score_page(page: dict | None) -> dict:
    """Information architecture from the home page labels (Inferred: labels, not tested tasks)."""
    out = {k: _unavailable(k, NEEDS_LIVE_REVIEW.get(k, "No measured tokens for this site.")) for k in WEIGHTS}
    if page and page.get("status") == "ok":
        ia = _Tally(WEIGHTS["information_architecture"])
        nav = len(page["top_nav"])
        if nav:
            ia.add(1 if 3 <= nav <= 9 else 0.5, 2, f"{nav} top navigation items")
        ia.add(1 if page["sections"] else 0, 1, f"{len(page['sections'])} home page sections")
        feats = " ".join(page["features"]).lower()
        ia.add(1 if "search" in feats else 0, 1, "Search on the home page" if "search" in feats else "No search seen on the home page")
        ia.add(1 if page["language_options"] else 0, 1, f"{len(page['language_options'])} language options" if page["language_options"] else "No language options seen")
        r = ia.result()
        r["confidence"] = "Inferred"
        out["information_architecture"] = r
    return _wrap(out)


def _wrap(criteria: dict) -> dict:
    checked = sum(v["checked"] for v in criteria.values())
    earned = sum(v["score"] or 0 for v in criteria.values())
    groups = {}
    for g, keys in GROUPS.items():
        ch = sum(criteria[k]["checked"] for k in keys)
        groups[g] = {"score": round(sum(criteria[k]["score"] or 0 for k in keys), 1), "checked": round(ch, 1),
                     "possible": sum(WEIGHTS[k] for k in keys), "confidence": "Measured" if ch else "Unavailable"}
    return {
        "criteria": criteria,
        "groups": groups,
        "earned": round(earned, 1),
        "checked": round(checked, 1),
        "percent_of_checked": round(earned / checked * 100, 1) if checked else None,
        "overall_100": None,
        "overall_note": "No overall score out of 100: visual quality, UX and performance need a live review. "
                        "Compare sites by percent_of_checked, and only across sites with similar 'checked' points.",
    }
