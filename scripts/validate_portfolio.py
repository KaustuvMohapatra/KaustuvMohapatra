"""Preflight checks for the unified pixel-art Arrakis profile (v6.2).

    python scripts/validate_portfolio.py           # offline checks
    python scripts/validate_portfolio.py --links   # also verify external URLs
"""
from pathlib import Path
import re
import sys
import urllib.request

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "arrakis"
GIF_BUDGET = {"hero-animated.gif": 2_000_000}
DEFAULT_GIF_BUDGET = 1_000_000
TOTAL_BUDGET = 6_000_000

REQUIRED_TEXT = [
    "Kaustuv Mohapatra",
    "Game Developer / AI Engineer",
    "### Visight", "@patch-notes", "@arena-survivor", "@cybercitysim",
    "@moon-garden", "@are-you-human", "@ai-asset-maker",
    "https://visight.vercel.app/",
    "https://kaustuvm.itch.io/patch-notes",
    "https://kaustuvm.itch.io/arena-survivor",
    "https://kaustuvm.itch.io/moon-garden",
    "https://kaustuvm.itch.io/are-you-human",
    "https://github.com/KaustuvMohapatra/AI-Game-Asset-Maker",
    "https://kaustuvmohapatra.github.io/ResumeSite/",
    "https://www.linkedin.com/in/kaustuv-mohapatra-b0538428b/",
    "mailto:kaustuv4@outlook.com",
    "<details>",
]
FORBIDDEN_TEXT = [
    "aurora", "ascii-portrait", "skillicons.dev", "assets/generated",
    "TypeMaker", "typemaker-pro", "RIFT",
    "Hogwarts", "Slytherin",
    "Founder of Visight", "SECTOR 00", "MedLingo", "AlexAI", "RELOAD",
    "Medieval Hauler", "EchoSim",
]
UNSUPPORTED_HTML = ["<script", "<style", "<iframe", "<link", "onclick=", "onload="]


def exports():
    return sorted(
        p for p in ASSETS.rglob("*")
        if p.is_file() and p.suffix in {".png", ".gif", ".svg", ".webp"} and p.name != "master-qa.png"
    )


def validate(check_links=False):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    errors = []

    for text in REQUIRED_TEXT:
        if text not in readme:
            errors.append("README missing: " + text)
    for text in FORBIDDEN_TEXT:
        if text in readme:
            errors.append("README contains removed/retired content: " + text)
    for tag in UNSUPPORTED_HTML:
        if tag in readme.lower():
            errors.append("GitHub strips this HTML: " + tag)

    refs = re.findall(r'(?:src|srcset)="(\./[^"]+)"', readme)
    for ref in refs:
        if not (ROOT / ref).is_file():
            errors.append("Broken local asset: " + ref)

    for tag in re.findall(r"<img\b[^>]*>", readme, flags=re.S | re.I):
        alt = re.search(r'alt="([^"]*)"', tag)
        if alt is None or not alt.group(1).strip():
            errors.append("Image missing non-empty alt text: " + tag[:90])

    total = 0
    referenced = {Path(r).name for r in refs}
    for path in exports():
        rel = path.relative_to(ROOT).as_posix()
        size = path.stat().st_size
        total += size
        if path.name not in referenced:
            errors.append("Exported asset not referenced by README: " + rel)
        try:
            with Image.open(path) as probe:
                probe.verify()
            with Image.open(path) as probe:
                probe.load()
                n_frames = getattr(probe, "n_frames", 1)
                loop = probe.info.get("loop")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Cannot decode {rel}: {exc}")
            continue
        if path.suffix == ".gif":
            if n_frames < 2 or loop != 0:
                errors.append("GIF must be animated and loop forever: " + rel)
            if size > GIF_BUDGET.get(path.name, DEFAULT_GIF_BUDGET):
                errors.append(f"GIF over budget ({size} bytes): {rel}")

    if total > TOTAL_BUDGET:
        errors.append(f"Total asset size {total} bytes exceeds budget {TOTAL_BUDGET}")

    if check_links:
        found = re.findall(r'\((https://[^)\s]+)\)|href="(https://[^"]+)"', readme)
        for url in sorted({u for pair in found for u in pair if u}):
            if "linkedin.com" in url:
                continue
            try:
                req = urllib.request.Request(url, method="GET", headers={"User-Agent": "profile-link-check"})
                urllib.request.urlopen(req, timeout=20)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Link failed: {url} ({exc})")

    if errors:
        raise ValueError("\n  ".join(["Portfolio validation failed:"] + errors))
    return len(exports()), total


if __name__ == "__main__":
    try:
        n, total = validate(check_links="--links" in sys.argv)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
    print(f"Portfolio validation passed: README and {n} pixel-art assets verified ({total / 1024 / 1024:.2f} MB).")
