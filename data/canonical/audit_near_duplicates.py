"""Create a review queue of perceptually similar source CAPTCHA images.

This is a candidate generator, not an automatic duplicate classifier. It never
changes data or split assignments; people must review candidate pairs first.
"""

import argparse
import csv
from pathlib import Path

from PIL import Image, ImageOps


def difference_hash(path: Path) -> int:
    """Return a 256-bit horizontal difference hash for a source image."""
    with Image.open(path) as image:
        gray = ImageOps.grayscale(image).resize((17, 16), Image.Resampling.LANCZOS)
        pixels = list(gray.tobytes())
    value = 0
    for y in range(16):
        for x in range(16):
            value = (value << 1) | (pixels[y * 17 + x] > pixels[y * 17 + x + 1])
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=Path("data/canonical/source_audit.csv"))
    parser.add_argument("--manifest", type=Path, default=Path("data/canonical/manifest.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/canonical/near_duplicate_candidates.csv"))
    parser.add_argument("--decisions", type=Path, default=Path("data/canonical/near_duplicate_decisions.csv"))
    parser.add_argument("--max-distance", type=int, default=12)
    args = parser.parse_args()

    with args.audit.open("r", newline="", encoding="utf-8-sig") as stream:
        audit = list(csv.DictReader(stream))
    with args.manifest.open("r", newline="", encoding="utf-8-sig") as stream:
        manifest = list(csv.DictReader(stream))
    decisions = {}
    if args.decisions.is_file():
        with args.decisions.open("r", newline="", encoding="utf-8-sig") as stream:
            for decision in csv.DictReader(stream):
                decisions[(decision["left_source_path"], decision["right_source_path"])] = decision

    canonical_by_source_id = {
        (row["source_dataset"], row["source_sample_id"]): row
        for row in manifest
    }
    records = []
    for row in audit:
        source_path = Path(row["source_path"])
        if not source_path.is_file():
            continue
        try:
            image_hash = difference_hash(source_path)
        except OSError:
            continue
        canonical = canonical_by_source_id.get((row["source_dataset"], row["source_sample_id"]))
        records.append((row, image_hash, canonical))

    pairs = []
    by_source = {}
    for item in records:
        by_source.setdefault(item[0]["source_dataset"], []).append(item)
    for source, source_records in sorted(by_source.items()):
        for i, (left, left_hash, left_canonical) in enumerate(source_records):
            for right, right_hash, right_canonical in source_records[i + 1:]:
                distance = (left_hash ^ right_hash).bit_count()
                if distance > args.max_distance:
                    continue
                pair_key = (left["source_path"], right["source_path"])
                decision = decisions.get(pair_key, {})
                left_split = left_canonical["split"] if left_canonical else ""
                right_split = right_canonical["split"] if right_canonical else ""
                pairs.append({
                    "source_dataset": source,
                    "left_source_path": left["source_path"],
                    "right_source_path": right["source_path"],
                    "left_file_sha256": left["file_sha256"],
                    "right_file_sha256": right["file_sha256"],
                    "left_status": left["status"],
                    "right_status": right["status"],
                    "left_split": left_split,
                    "right_split": right_split,
                    "cross_split": bool(left_split and right_split and left_split != right_split),
                    "dhash_hamming_distance": distance,
                    "review_status": decision.get("review_status", "pending"),
                    "review_notes": decision.get("review_notes", ""),
                })

    fields = ["source_dataset", "left_source_path", "right_source_path", "left_file_sha256",
              "right_file_sha256", "left_status", "right_status", "left_split", "right_split",
              "cross_split", "dhash_hamming_distance", "review_status", "review_notes"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(pairs, key=lambda pair: (pair["dhash_hamming_distance"],
                                                         pair["left_source_path"], pair["right_source_path"])))
    print(f"Candidate pairs: {len(pairs)} (256-bit dHash Hamming distance <= {args.max_distance})")
    print(f"Cross-split selected pairs: {sum(p['cross_split'] for p in pairs)}")


if __name__ == "__main__":
    main()
