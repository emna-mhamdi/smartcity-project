"""
Convert CLIP _labeling_log.json → dashboard-ready labels.json

Usage:
    python convert_log.py --data data/raw
    python convert_log.py --data data/raw --category road_crack
"""

import argparse
import json
from pathlib import Path

TIERS = {"low", "medium", "high"}
REVIEW_THRESHOLD   = 0.60   # below this → needs_review
UNCERTAIN_THRESHOLD = 0.45  # below this → is_uncertain (skipped by CLIP)

def convert_category(category_dir: Path, category: str) -> list[dict]:
    log_path = category_dir / "_labeling_log.json"
    if not log_path.exists():
        print(f"  ⚠️  No _labeling_log.json in {category_dir}, skipping.")
        return []

    with open(log_path) as f:
        rows = json.load(f)

    out = []
    for row in rows:
        tier       = row.get("tier", "uncertain")
        confidence = row.get("confidence", 0.0)
        filename   = row.get("file", "")

        # Reconstruct the image path based on where CLIP moved/copied it
        if tier in TIERS:
            image_path = str(category_dir / tier / filename)
        else:
            image_path = str(category_dir / filename)  # wasn't moved (uncertain)

        is_uncertain  = tier == "uncertain"
        needs_review  = not is_uncertain and confidence < REVIEW_THRESHOLD

        out.append({
            "image_filename": filename,
            "image_path":     image_path,
            "label":          f"{category}_{tier}" if tier in TIERS else f"{category}_uncertain",
            "category":       category,
            "gravity":        tier if tier in TIERS else "unknown",
            "confidence":     round(confidence, 4),
            "needs_review":   needs_review,
            "is_uncertain":   is_uncertain,
            "flags":          _build_flags(confidence, tier),
            "reasoning":      _build_reasoning(confidence, tier, row.get("scores", {})),
        })

    return out


def _build_flags(confidence: float, tier: str) -> list[str]:
    flags = []
    if tier == "uncertain":
        flags.append("clip-skipped")
    if 0 < confidence < UNCERTAIN_THRESHOLD:
        flags.append("low-conf")
    if UNCERTAIN_THRESHOLD <= confidence < REVIEW_THRESHOLD:
        flags.append("mid-conf")
    return flags


def _build_reasoning(confidence: float, tier: str, scores: dict) -> str:
    if not scores:
        return ""
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top = sorted_scores[0]
    runner = sorted_scores[1] if len(sorted_scores) > 1 else None
    msg = f"Best match: {top[0]} ({top[1]:.0%})"
    if runner:
        msg += f", runner-up: {runner[0]} ({runner[1]:.0%})"
    if confidence < REVIEW_THRESHOLD:
        msg += " — low confidence, manual review recommended"
    return msg


def main():
    parser = argparse.ArgumentParser(description="Convert CLIP logs to dashboard JSON")
    parser.add_argument("--data", "-d", required=True, help="Root data folder")
    parser.add_argument("--category", "-c", default=None, help="Single category (default: all)")
    parser.add_argument("--output", "-o", default=None, help="Output path (default: data/labels.json)")
    args = parser.parse_args()

    data_root = Path(args.data)
    output_path = Path(args.output) if args.output else data_root / "labels.json"

    if args.category:
        dirs = [(data_root / args.category, args.category)]
    else:
        dirs = [
            (p, p.name) for p in sorted(data_root.iterdir())
            if p.is_dir() and p.name not in TIERS and not p.name.startswith("_")
        ]

    all_rows = []
    for cat_dir, cat_name in dirs:
        print(f"Converting {cat_name}...")
        rows = convert_category(cat_dir, cat_name)
        all_rows.extend(rows)
        print(f"  → {len(rows)} entries")

    with open(output_path, "w") as f:
        json.dump(all_rows, f, indent=2)

    needs_review  = sum(1 for r in all_rows if r["needs_review"])
    is_uncertain  = sum(1 for r in all_rows if r["is_uncertain"])
    print(f"\n✅ Saved {len(all_rows)} entries to {output_path}")
    print(f"   Needs review : {needs_review}")
    print(f"   Uncertain    : {is_uncertain}")
    print(f"   Auto-labeled : {len(all_rows) - needs_review - is_uncertain}")
    print(f"\n💡 Open the dashboard HTML and load {reviewDashboard.html}")


if __name__ == "__main__":
    main()