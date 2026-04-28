import argparse
import json
import shutil
from pathlib import Path
 
import torch
from PIL import Image, UnidentifiedImageError
from transformers import CLIPModel, CLIPProcessor
from tqdm import tqdm
 
# ── Severity prompts per category ────────────────────────────────────────────
# Add / edit categories and prompts to match your dataset.
# Each tier has multiple prompts — more prompts = more robust scoring.
 
CATEGORY_PROMPTS: dict[str, dict[str, list[str]]] = {
    "road_crack": {
        "low": [
            "a photo of a hairline crack on a road surface",
            "superficial surface crack on asphalt, no pothole, minimal damage",
            "thin barely visible crack on pavement",
        ],
        "medium": [
            "a photo of multiple visible cracks on a road surface",
            "moderate road damage with several cracks and surface deterioration",
            "cracked asphalt with noticeable surface damage",
        ],
        "high": [
            "a photo of a deep pothole in the road",
            "severe road damage, structural failure, dangerous road condition",
            "large pothole or road collapse, road partially impassable",
        ],
    },
    "streetlight": {
        "low": [
            "a streetlight that is slightly dim or flickering",
            "a street lamp with minor cosmetic damage",
            "a streetlight working but slightly degraded",
        ],
        "medium": [
            "a streetlight that is not working or broken",
            "a damaged street lamp, partially lit or tilted",
            "a streetlight with visible damage to its pole or fixture",
        ],
        "high": [
            "a streetlight pole knocked down or collapsed",
            "a completely destroyed streetlight, major hazard",
            "a fallen street lamp blocking the road, severe danger",
        ],
    },
    "garbage": {
        "low": [
            "a small amount of litter or a few pieces of garbage on the street",
            "minor trash scattered on a sidewalk",
            "a slightly overflowing garbage bin",
        ],
        "medium": [
            "a significant pile of garbage on the street",
            "an overflowing trash container with waste spilling out",
            "moderate illegal dumping on a roadside",
        ],
        "high": [
            "a large illegal dump site blocking the road",
            "massive amounts of garbage creating a public health hazard",
            "severe waste accumulation covering the street or sidewalk",
        ],
    },
    # ── Add more categories below ─────────────────────────────────────────
    # "pothole": { "low": [...], "medium": [...], "high": [...] },
    # "graffiti": { "low": [...], "medium": [...], "high": [...] },
}
 
# Fallback prompts used when a category has no custom entry above
FALLBACK_PROMPTS: dict[str, list[str]] = {
    "low": [
        "minor damage, low severity, small issue",
        "slight problem, minimal impact, superficial defect",
    ],
    "medium": [
        "moderate damage, medium severity, noticeable problem",
        "significant issue, moderate impact, visible defect",
    ],
    "high": [
        "severe damage, high severity, dangerous condition",
        "critical failure, major hazard, urgent repair needed",
    ],
}
 
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff", ".tif"}
TIERS = ["low", "medium", "high"]
 
 
# ── Model ────────────────────────────────────────────────────────────────────
def load_clip(device: str):
    print("⏳ Loading CLIP (openai/clip-vit-base-patch32)…")
    model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
    processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    model.eval().to(device)
    print("✅ CLIP ready\n")
    return model, processor
 
 
# ── Core classification ───────────────────────────────────────────────────────
def classify_severity(
    image_path: Path,
    prompts: dict[str, list[str]],
    model: CLIPModel,
    processor: CLIPProcessor,
    device: str,
) -> tuple[str, float, dict[str, float]]:
    """
    Returns (tier, confidence, per_tier_scores).
    """
    image = Image.open(image_path).convert("RGB")
 
    all_texts: list[str] = []
    tier_map: list[str] = []
    for tier in TIERS:
        for p in prompts[tier]:
            all_texts.append(p)
            tier_map.append(tier)
 
    inputs = processor(
        text=all_texts, images=image, return_tensors="pt", padding=True
    ).to(device)
 
    with torch.no_grad():
        logits = model(**inputs).logits_per_image[0]
        probs = logits.softmax(dim=0).cpu().tolist()
 
    scores: dict[str, float] = {t: 0.0 for t in TIERS}
    for prob, tier in zip(probs, tier_map):
        scores[tier] += prob
 
    total = sum(scores.values())
    scores = {t: v / total for t, v in scores.items()}
    best = max(scores, key=scores.__getitem__)
    return best, scores[best], scores
 
 
# ── Process one category folder ───────────────────────────────────────────────
def process_category(
    category_dir: Path,
    model: CLIPModel,
    processor: CLIPProcessor,
    device: str,
    dry_run: bool,
    copy: bool,
    min_confidence: float,
) -> dict:
    category = category_dir.name
    prompts = CATEGORY_PROMPTS.get(category, FALLBACK_PROMPTS)
 
    if category not in CATEGORY_PROMPTS:
        print(f"  ⚠️  No custom prompts for '{category}' — using fallback prompts.")
        print(f"      Add custom prompts in CATEGORY_PROMPTS for better accuracy.\n")
 
    # Collect images that are NOT already in a tier subfolder
    images: list[Path] = []
    for ext in IMAGE_EXTS:
        for p in category_dir.glob(f"*{ext}"):
            if p.parent.name not in TIERS:
                images.append(p)
        for p in category_dir.glob(f"*{ext.upper()}"):
            if p.parent.name not in TIERS:
                images.append(p)
 
    if not images:
        print(f"  ℹ️  No unlabelled images found in {category_dir}")
        return {"category": category, "total": 0, "skipped": 0, "labelled": {t: 0 for t in TIERS}}
 
    print(f"  📁 {category}  —  {len(images)} image(s) to label")
 
    # Create tier subdirs
    if not dry_run:
        for tier in TIERS:
            (category_dir / tier).mkdir(exist_ok=True)
 
    stats = {"labelled": {t: 0 for t in TIERS}, "skipped": 0}
    log_rows = []
 
    for img_path in tqdm(images, desc=f"    labelling", unit="img", leave=False):
        try:
            tier, confidence, scores = classify_severity(
                img_path, prompts, model, processor, device
            )
        except (UnidentifiedImageError, Exception) as e:
            tqdm.write(f"    ⚠️  Skipped {img_path.name}: {e}")
            stats["skipped"] += 1
            continue
 
        if confidence < min_confidence:
            tqdm.write(
                f"    ⏭️  {img_path.name} → uncertain ({confidence:.0%} < {min_confidence:.0%}), skipped"
            )
            stats["skipped"] += 1
            log_rows.append({
                "file": img_path.name, "tier": "uncertain",
                "confidence": round(confidence, 4), "scores": {k: round(v, 4) for k, v in scores.items()}
            })
            continue
 
        dest = category_dir / tier / img_path.name
        log_rows.append({
            "file": img_path.name, "tier": tier,
            "confidence": round(confidence, 4),
            "scores": {k: round(v, 4) for k, v in scores.items()}
        })
 
        if not dry_run:
            if copy:
                shutil.copy2(img_path, dest)
            else:
                shutil.move(str(img_path), dest)
 
        stats["labelled"][tier] += 1
 
    # Save per-category JSON log
    if not dry_run and log_rows:
        log_path = category_dir / "_labeling_log.json"
        with open(log_path, "w") as f:
            json.dump(log_rows, f, indent=2)
 
    total_labelled = sum(stats["labelled"].values())
    print(
        f"  ✅ {category}: "
        f"low={stats['labelled']['low']}  "
        f"medium={stats['labelled']['medium']}  "
        f"high={stats['labelled']['high']}  "
        f"skipped={stats['skipped']}"
        + (" [DRY RUN — nothing moved]" if dry_run else "")
    )
    print()
 
    return {
        "category": category,
        "total": total_labelled + stats["skipped"],
        "skipped": stats["skipped"],
        "labelled": stats["labelled"],
    }
 
 
# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="CLIP zero-shot severity labeler for municipal infrastructure images"
    )
    parser.add_argument(
        "--data", "-d", required=True,
        help="Root data folder containing category subfolders"
    )
    parser.add_argument(
        "--category", "-c", default=None,
        help="Process only this category (default: all subfolders)"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Simulate without moving any files"
    )
    parser.add_argument(
        "--copy", action="store_true",
        help="Copy files instead of moving them (keeps originals)"
    )
    parser.add_argument(
        "--min-confidence", type=float, default=0.40,
        help="Skip images below this confidence threshold (default: 0.40)"
    )
    parser.add_argument(
        "--device", default="cuda" if torch.cuda.is_available() else "cpu",
        help="Torch device: cpu | cuda | mps"
    )
    args = parser.parse_args()
 
    data_root = Path(args.data)
    if not data_root.is_dir():
        print(f"❌ Error: {data_root} is not a directory.")
        return
 
    model, processor = load_clip(args.device)
 
    # Determine which category folders to process
    if args.category:
        category_dirs = [data_root / args.category]
        if not category_dirs[0].is_dir():
            print(f"❌ Category folder not found: {category_dirs[0]}")
            return
    else:
        category_dirs = [
            p for p in sorted(data_root.iterdir())
            if p.is_dir() and p.name not in TIERS and not p.name.startswith("_")
        ]
        if not category_dirs:
            print(f"❌ No category subfolders found in {data_root}")
            return
 
    print(f"🔍 Found {len(category_dirs)} category folder(s): {[d.name for d in category_dirs]}\n")
    if args.dry_run:
        print("⚠️  DRY RUN — no files will be moved\n")
 
    all_stats = []
    for cat_dir in category_dirs:
        stats = process_category(
            cat_dir, model, processor, args.device,
            dry_run=args.dry_run,
            copy=args.copy,
            min_confidence=args.min_confidence,
        )
        all_stats.append(stats)
 
    # Summary
    print("─" * 50)
    print("📊 Summary")
    print("─" * 50)
    grand_total = 0
    for s in all_stats:
        total = sum(s["labelled"].values())
        grand_total += total
        print(
            f"  {s['category']:20s}  "
            f"low={s['labelled']['low']:4d}  "
            f"medium={s['labelled']['medium']:4d}  "
            f"high={s['labelled']['high']:4d}  "
            f"skipped={s['skipped']:4d}"
        )
    print(f"\n  Total images labelled: {grand_total}")
 
    if not args.dry_run:
        print("\n✅ Done. Each category folder now has low/ medium/ high/ subfolders.")
        print("   A _labeling_log.json was saved in each category folder.")
        print("\n💡 Next step: spot-check ~10% of images per tier, then run the trainer.")
 
 
if __name__ == "__main__":
    main()