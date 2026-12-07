#!/usr/bin/env python3
"""
Deterministic validator for the design-craft skill AND generated UI/HTML/CSS files.

Usage:
  python validate_ui.py --skill                      # Validate skill engineering standards
  python validate_ui.py --ui path/to/file.html       # Audit an HTML/CSS UI file against design-craft rules
  python validate_ui.py --all                        # Validate skill + showcase pages + showcase/demos
"""

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent

# Pictographic emoji only: the U+1F000+ blocks, the BMP characters that render as emoji by
# default, and any symbol forced to emoji style with VS16 (U+FE0F). Typographic marks such as
# check, cross, star and menu glyphs stay allowed.
EMOJI_UI_RE = re.compile(
    "[\U0001F000-\U0001FAFF]"
    "|[\u231A\u231B\u23E9-\u23EC\u23F0\u23F3\u25FD\u25FE\u2614\u2615\u2648-\u2653\u267F\u2693\u26A1"
    "\u26AA\u26AB\u26BD\u26BE\u26C4\u26C5\u26CE\u26D4\u26EA\u26F2\u26F3\u26F5\u26FA\u26FD\u2705"
    "\u270A\u270B\u2728\u274C\u274E\u2753-\u2755\u2757\u2795-\u2797\u27B0\u27BF\u2B1B\u2B1C\u2B50\u2B55]"
    "|[\u2000-\u2BFF]\uFE0F"
)
AI_SLOP_STATS_RE = re.compile(r"\b(99\.9%|10K\+|100K\+|24/7 support)\b", re.I)
PURPLE_BLUE_GRAD_RE = re.compile(
    r"linear-gradient\([^)]*(#8b5cf6|#7c3aed|#a855f7|#6366f1|purple)[^)]*(#3b82f6|#2563eb|#06b6d4|blue)",
    re.I,
)
RAW_HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")


def validate_skill() -> list[dict]:
    issues = []
    skill_md = SKILL_ROOT / "SKILL.md"
    if not skill_md.exists():
        return [{"level": "FAIL", "check": "SKILL.md exists", "detail": "Missing SKILL.md"}]

    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        issues.append({"level": "FAIL", "check": "YAML frontmatter", "detail": "Missing or invalid YAML frontmatter"})
        return issues

    fm, body = m.group(1), m.group(2)
    desc_m = re.search(r"^description:\s*(.+)$", fm, re.M)
    if not desc_m:
        issues.append({"level": "FAIL", "check": "description present", "detail": "Missing description in YAML"})
    else:
        desc_words = len(desc_m.group(1).strip().split())
        if desc_words > 40:
            issues.append({"level": "FAIL", "check": "description <= 40 words", "detail": f"Found {desc_words} words"})
        else:
            issues.append({"level": "PASS", "check": "description <= 40 words", "detail": f"{desc_words} words"})

    body_words = len(body.split())
    if body_words > 350:
        issues.append({"level": "FAIL", "check": "SKILL.md core <= 350 words", "detail": f"Found {body_words} words"})
    else:
        issues.append({"level": "PASS", "check": "SKILL.md core <= 350 words", "detail": f"{body_words} words"})

    required_phrases = ["Priority", "Escape Hatch", "Tool-less", "references/"]
    for phrase in required_phrases:
        if phrase.lower() not in body.lower():
            issues.append({"level": "FAIL", "check": f"Contains '{phrase}'", "detail": "Missing required guardrail section"})
        else:
            issues.append({"level": "PASS", "check": f"Contains '{phrase}'", "detail": "Present"})

    # Check referenced files exist
    for rel in re.findall(r"`((?:references|templates|scripts|showcase|platforms)/[^`\s,]+)`", body):
        if not (SKILL_ROOT / rel).exists():
            issues.append({"level": "FAIL", "check": f"Link {rel}", "detail": "File does not exist"})
        else:
            issues.append({"level": "PASS", "check": f"Link {rel}", "detail": "Exists"})

    return issues


def audit_ui_file(path: Path) -> list[dict]:
    issues = []
    if not path.exists():
        return [{"level": "FAIL", "check": "File exists", "detail": str(path)}]

    content = path.read_text(encoding="utf-8", errors="ignore")

    # 1. Reduced motion support
    if "prefers-reduced-motion" in content:
        issues.append({"level": "PASS", "check": "prefers-reduced-motion", "detail": "Supported"})
    else:
        issues.append({"level": "WARN", "check": "prefers-reduced-motion", "detail": "Missing @media (prefers-reduced-motion: reduce)"})

    # 2. Focus-visible accessibility
    if "focus-visible" in content:
        issues.append({"level": "PASS", "check": "focus-visible", "detail": "Keyboard focus ring styled"})
    else:
        issues.append({"level": "WARN", "check": "focus-visible", "detail": "No :focus-visible rule detected"})

    # 3. Semantic CSS custom properties (:root)
    if ":root" in content and "--" in content:
        issues.append({"level": "PASS", "check": "CSS Design Tokens", "detail": ":root custom properties present"})
    else:
        issues.append({"level": "FAIL", "check": "CSS Design Tokens", "detail": "Missing :root CSS tokens"})

    # 4. AI Slop purple-blue gradient check
    if PURPLE_BLUE_GRAD_RE.search(content):
        issues.append({"level": "WARN", "check": "De-AI gradient check", "detail": "Detected cliché purple→blue gradient"})
    else:
        issues.append({"level": "PASS", "check": "De-AI gradient check", "detail": "No cliché purple→blue gradient"})

    # 5. Fake placeholder stats check
    slop_stats = AI_SLOP_STATS_RE.findall(content)
    if slop_stats:
        issues.append({"level": "WARN", "check": "De-AI copy check", "detail": f"Generic stats found: {set(slop_stats)}"})
    else:
        issues.append({"level": "PASS", "check": "De-AI copy check", "detail": "No fake 10K+/99.9% stats"})

    # 6. Disabled opacity: 0.5 anti-pattern
    if re.search(r":disabled\s*\{[^}]*opacity\s*:\s*0?\.5", content, re.S):
        issues.append({"level": "WARN", "check": "Disabled button pattern", "detail": "Found opacity: 0.5 on :disabled; prefer explicit state colors or aria-busy"})
    else:
        issues.append({"level": "PASS", "check": "Disabled button pattern", "detail": "Clean"})

    # 7. Touch-safe hover guard (@media (hover: hover))
    if "hover: hover" in content:
        issues.append({"level": "PASS", "check": "Touch-safe hover guard", "detail": "@media (hover: hover) present"})
    else:
        issues.append({"level": "WARN", "check": "Touch-safe hover guard", "detail": "Missing @media (hover: hover) guard for pointer-only hover states"})

    # 8. Raw hex leakage outside :root / [data-theme] inside every <style> block
    style_blocks = re.findall(r"<style[^>]*>(.*?)</style>", content, re.S | re.I)
    if style_blocks:
        css_body = re.sub(r":root\s*\{[^}]*\}", "", "\n".join(style_blocks), flags=re.S)
        css_body = re.sub(r"\[data-theme[^\]]*\]\s*\{[^}]*\}", "", css_body, flags=re.S)
        hex_leaks = len(RAW_HEX_RE.findall(css_body))
        if hex_leaks <= 5:
            issues.append({"level": "PASS", "check": "CSS token discipline", "detail": f"{hex_leaks} raw hex outside :root"})
        else:
            issues.append({"level": "WARN", "check": "CSS token discipline", "detail": f"{hex_leaks} raw hex values outside :root; move to CSS custom properties"})

    # 9. Check local relative image assets resolve cleanly (excluding <script> template strings)
    html_no_script = re.sub(r"<script[^>]*>.*?</script>", "", content, flags=re.S | re.I)
    broken_imgs = []
    for src in re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', html_no_script, re.I):
        if src.startswith(("http://", "https://", "data:")) or "${" in src:
            continue
        target = (path.parent / src).resolve()
        if not target.exists():
            broken_imgs.append(src)
    if broken_imgs:
        issues.append({"level": "FAIL", "check": "Local image assets", "detail": f"{len(broken_imgs)} broken paths: {broken_imgs[:3]}"})
    else:
        issues.append({"level": "PASS", "check": "Local image assets", "detail": "All local <img> paths verified"})

    # 10. Emoji used as UI icons (De-AI telltale #4), in markup and in scripts that build markup
    no_comments = re.sub(r"<!--.*?-->", "", content, flags=re.S)
    no_comments = re.sub(r"<style[^>]*>.*?</style>", "", no_comments, flags=re.S | re.I)
    emoji = EMOJI_UI_RE.findall(no_comments)
    if emoji:
        sample = " ".join(sorted(set(emoji))[:8])
        issues.append({"level": "WARN", "check": "De-AI emoji icons", "detail": f"{len(emoji)} emoji found ({sample}); use one vector icon set"})
    else:
        issues.append({"level": "PASS", "check": "De-AI emoji icons", "detail": "No emoji used as icons"})

    return issues


def print_report(title: str, issues: list[dict], compact: bool = False) -> int:
    fails = sum(1 for it in issues if it["level"] == "FAIL")
    warns = sum(1 for it in issues if it["level"] == "WARN")
    passes = len(issues) - fails - warns
    if compact and not fails and not warns:
        print(f"[OK] {title}: {passes} PASS")
        return 0
    print(f"\n=== {title} ===")
    for it in issues:
        print(f"  [{it['level']:4s}] {it['check']}: {it['detail']}")
    print(f"Summary: {passes} PASS, {warns} WARN, {fails} FAIL")
    return fails


def use_utf8_output() -> None:
    """Windows pipes default to cp1252, which cannot print the arrows and emoji in these reports."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    use_utf8_output()
    parser = argparse.ArgumentParser(description="Deterministic validator for design-craft skill and UI files")
    parser.add_argument("--skill", action="store_true", help="Validate SKILL.md and skill folder")
    parser.add_argument("--ui", type=str, help="Audit a specific HTML/CSS file")
    parser.add_argument("--all", action="store_true", help="Validate skill, showcase/*.html and showcase/demos/*.html")
    args = parser.parse_args()

    total_fails = 0
    if args.skill or args.all or (not args.ui):
        total_fails += print_report("Skill Engineering Audit", validate_skill())

    if args.ui:
        total_fails += print_report(f"UI Audit: {args.ui}", audit_ui_file(Path(args.ui)))

    if args.all:
        showcase_dir = SKILL_ROOT / "showcase"
        if showcase_dir.exists():
            # Hub pages + the 35 multi-page demos.
            pages = sorted(showcase_dir.glob("*.html")) + sorted((showcase_dir / "demos").glob("*.html"))
            print()
            for page in pages:
                rel = page.relative_to(showcase_dir).as_posix()
                total_fails += print_report(f"Showcase Audit: {rel}", audit_ui_file(page), compact=True)

    sys.exit(1 if total_fails > 0 else 0)


if __name__ == "__main__":
    main()
