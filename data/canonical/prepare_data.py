"""Chuẩn hóa export COCO của Roboflow (data/raw/<nguồn>/**) thành canonical dataset.

Chạy từ repository root:  python data/canonical/prepare_data.py   (cần: pip install pillow)
"""
import csv, hashlib, json, random, re, shutil, string, sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from common.data.validation import validate_annotation_document, validate_manifest_record

RAW, OUT = ROOT / "data/raw", ROOT / "data/canonical"
SEED, RATIOS = 42, {"train": 0.8, "valid": 0.1, "test": 0.1}
VOCAB = string.digits + string.ascii_lowercase + string.ascii_uppercase
CAT_ID = {c: i for i, c in enumerate(VOCAB, 1)}
CATEGORIES = [{"id": i, "name": c} for c, i in CAT_ID.items()]
# Nguồn có tên file chính là nội dung CAPTCHA -> dùng để phát hiện annotation thiếu/sai
FILENAME_IS_TEXT = {"bib_captcha4", "solver_captcha2"}


def original_stem(name):
    """'ab12_png.rf.<hash>.jpg' -> 'ab12'"""
    stem = name.split(".rf.")[0]
    return re.sub(r"([_.](png|jpe?g))+$", "", stem, flags=re.I) 


def iou(a, b):
    w = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    h = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    return w * h / (a[2] * a[3] + b[2] * b[3] - w * h)


def read_sample(source, path, anns, names):
    """Trả về (sample, None) hoặc (None, lý do loại)."""
    if not path.is_file():
        return None, "missing_image"
    try:
        with Image.open(path) as im:
            W, H = im.size
            image_format = im.format or path.suffix.lstrip(".").upper()
            image_mode = im.mode
            has_alpha = "A" in im.getbands() or "transparency" in im.info
            pixel_digest = hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()
        file_digest = hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None, "broken_image"
    if not anns:
        return None, "no_annotation"
    boxes = []
    for a in anns:
        label = names[a["category_id"]]
        if label not in CAT_ID:
            return None, f"label_outside_vocab:{label}"
        x, y, w, h = map(float, a["bbox"])
        if x < -1 or y < -1 or x + w > W + 1 or y + h > H + 1:
            return None, "box_outside_image"
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        if x1 <= x0 or y1 <= y0:
            return None, "degenerate_box"
        boxes.append((label, [round(x0, 2), round(y0, 2), round(x1 - x0, 2), round(y1 - y0, 2)]))
    boxes.sort(key=lambda b: b[1][0] + b[1][2] / 2)
    if any(iou(p[1], q[1]) > 0.6 for p, q in zip(boxes, boxes[1:])):
        return None, "overlapping_boxes"
    centers = [b[1][1] + b[1][3] / 2 for b in boxes]
    median_h = sorted(b[1][3] for b in boxes)[len(boxes) // 2]
    if max(centers) - min(centers) > median_h:
        return None, "possible_multiline"
    stem = original_stem(path.name)
    text = "".join(b[0] for b in boxes)
    if source in FILENAME_IS_TEXT:
        if text.lower() != stem.lower() or len(text) != len(stem):
            return None, f"text_mismatch:boxes={text},file={stem}"
        # This export labels every glyph as lowercase, while its original
        # filename retains CAPTCHA casing. Use that source ground truth only
        # after the character sequence matches case-insensitively.
        boxes = [(stem[i], box) for i, (_, box) in enumerate(boxes)]
        text = stem
    return dict(source=source, path=path, stem=stem, text=text, boxes=boxes,
                size=(W, H), image_format=image_format, file_bytes=path.stat().st_size,
                image_mode=image_mode, has_alpha=has_alpha,
                file_sha256=file_digest, pixel_sha256=pixel_digest), None


def collect():
    samples, rejected, audit, seen_digest, seen_pixel, seen_orig = [], [], [], set(), set(), set()
    for ann_file in sorted(RAW.glob("*/**/_annotations.coco.json")):
        source = ann_file.relative_to(RAW).parts[0]
        doc = json.loads(ann_file.read_text(encoding="utf-8"))
        names = {c["id"]: c["name"] for c in doc["categories"]}
        by_image = defaultdict(list)
        for a in doc["annotations"]:
            by_image[a["image_id"]].append(a)
        for im in sorted(doc["images"], key=lambda i: i["file_name"]):
            path = ann_file.parent / im["file_name"]
            anns = by_image[im["id"]]
            image_audit = {"file_format": "", "width": "", "height": "", "image_mode": "",
                           "has_alpha": "", "file_bytes": "",
                           "file_sha256": "", "pixel_sha256": ""}
            if path.is_file():
                image_audit["file_bytes"] = path.stat().st_size
                image_audit["file_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                try:
                    with Image.open(path) as audit_image:
                        image_audit.update(file_format=audit_image.format or path.suffix.lstrip(".").upper(),
                                           width=audit_image.width, height=audit_image.height,
                                           image_mode=audit_image.mode,
                                           has_alpha=("A" in audit_image.getbands() or
                                                      "transparency" in audit_image.info),
                                           pixel_sha256=hashlib.sha256(
                                               audit_image.convert("RGB").tobytes()).hexdigest())
                except OSError:
                    pass
            s, reason = read_sample(source, path, anns, names)
            if s:
                key = (source, s["stem"])
                if s["file_sha256"] in seen_digest or s["pixel_sha256"] in seen_pixel:
                    reason = "exact_duplicate"
                elif key in seen_orig:
                    reason = "augmented_variant"
                else:
                    seen_digest.add(s["file_sha256"])
                    seen_pixel.add(s["pixel_sha256"])
                    seen_orig.add(key)
                    samples.append(s)
            if reason:
                rejected.append([source, path.relative_to(ROOT).as_posix(), reason])
            audit.append({
                "source_dataset": source,
                "source_path": path.relative_to(ROOT).as_posix(),
                "source_split": path.parent.name,
                "source_sample_id": original_stem(path.name),
                "source_group_id": hashlib.sha256(
                    f"{source}\0{original_stem(path.name)}".encode("utf-8")).hexdigest()[:20],
                "file_name": path.name,
                "file_format": image_audit["file_format"],
                "width": image_audit["width"],
                "height": image_audit["height"],
                "image_mode": image_audit["image_mode"],
                "has_alpha": image_audit["has_alpha"],
                "file_bytes": image_audit["file_bytes"],
                "file_sha256": image_audit["file_sha256"],
                "pixel_rgb_sha256": image_audit["pixel_sha256"],
                "annotation_count": len(anns),
                "status": "accepted_candidate" if not reason else "rejected",
                "reason": reason or "",
            })
    return samples, rejected, audit


def assign_splits(samples):
    """Cùng captcha_text -> cùng split (tránh rò rỉ bản gần trùng giữa các tập)."""
    groups = defaultdict(list)
    for s in samples:
        groups[s["text"]].append(s)
    by_source = defaultdict(list)
    for text in sorted(groups):
        by_source[groups[text][0]["source"]].append(groups[text])
    rng = random.Random(SEED)
    for source in sorted(by_source):
        gs = by_source[source]
        rng.shuffle(gs)
        total, done = sum(map(len, gs)), 0
        for g in gs:
            frac = (done + len(g) / 2) / total
            split = "train" if frac < RATIOS["train"] else \
                    "valid" if frac < RATIOS["train"] + RATIOS["valid"] else "test"
            for s in g:
                s["split"] = split
            done += len(g)


def write(samples, rejected, audit, candidates):
    for split in RATIOS:
        d = OUT / "images" / split
        d.mkdir(parents=True, exist_ok=True)
        for f in d.iterdir():
            if f.name != ".gitkeep":
                f.unlink()
    (OUT / "annotations").mkdir(exist_ok=True)
    review_dir = OUT / "review"
    review_dir.mkdir(exist_ok=True)
    for old_review in review_dir.glob("*.png"):
        old_review.unlink()
    docs = {s: {"images": [], "annotations": [], "categories": CATEGORIES} for s in RATIOS}
    rows, ann_id, reviewed = [], 0, Counter()
    annotation_audit = []
    selected_keys = {(s["source"], s["stem"], s["file_sha256"]) for s in samples}
    for row in audit:
        key = (row["source_dataset"], row["source_sample_id"], row["file_sha256"])
        if row["status"] == "accepted_candidate":
            if key in selected_keys:
                row["status"] = "selected"
            else:
                row["status"] = "not_selected"
                row["reason"] = "sampling_cap"
    for n, s in enumerate(samples, 1):
        # Stable ID is content-derived and does not encode the filename/ground-truth text.
        sid_seed = f"{s['source']}\0{s['file_sha256']}".encode("utf-8")
        sid = "sample_" + hashlib.sha256(sid_seed).hexdigest()[:20]
        rel = f"images/{s['split']}/{sid}{s['path'].suffix.lower()}"
        shutil.copy2(s["path"], OUT / rel)
        docs[s["split"]]["images"].append(
            {"id": n, "image_id": sid, "file_name": rel, "width": s["size"][0], "height": s["size"][1]})
        for i, (label, box) in enumerate(s["boxes"]):
            ann_id += 1
            docs[s["split"]]["annotations"].append(
                {"id": ann_id, "image_id": n, "category_id": CAT_ID[label], "bbox": box,
                 "area": round(box[2] * box[3], 2), "iscrowd": 0, "char_index": i})
        text_match = s["text"] == s["stem"] if s["source"] in FILENAME_IS_TEXT else True
        boxes_in_bounds = all(x >= 0 and y >= 0 and x + w <= s["size"][0] + 1 and
                              y + h <= s["size"][1] + 1 for _, (x, y, w, h) in s["boxes"])
        annotation_audit.append({
            "image_id": sid,
            "source_dataset": s["source"],
            "source_sample_id": s["stem"],
            "split": s["split"],
            "annotation_count": len(s["boxes"]),
            "captcha_length": len(s["text"]),
            "filename_text_match": text_match,
            "char_index_contiguous": len(s["boxes"]) == len(s["text"]),
            "boxes_in_bounds": boxes_in_bounds,
            "status": "pass" if text_match and boxes_in_bounds and len(s["boxes"]) == len(s["text"]) else "fail",
        })
        row = dict(image_id=sid, file_name=rel, captcha_text=s["text"], split=s["split"],
                   source_dataset=s["source"], source_sample_id=s["stem"],
                   width=s["size"][0], height=s["size"][1], file_format=s["image_format"],
                   sha256=s["file_sha256"], cluster_id=None)
        validate_manifest_record(row)
        rows.append(row)
        if reviewed[s["source"]] < 30:  # ảnh vẽ box để kiểm tra bằng mắt
            reviewed[s["source"]] += 1
            with Image.open(s["path"]) as im:
                im = im.convert("RGB")
                draw = ImageDraw.Draw(im)
                for label, (x, y, w, h) in s["boxes"]:
                    draw.rectangle([x, y, x + w, y + h], outline="red")
                    draw.text((x, max(y - 10, 0)), label, fill="red")
                im.save(OUT / "review" / f"{s['source']}_{sid}_{s['text']}.png")
    for split, doc in docs.items():
        validate_annotation_document(doc)
        (OUT / f"annotations/instances_{split}.json").write_text(json.dumps(doc), encoding="utf-8")
    with open(OUT / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "annotation_audit.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["image_id", "source_dataset", "source_sample_id", "split", "annotation_count",
                  "captcha_length", "filename_text_match", "char_index_contiguous", "boxes_in_bounds", "status"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(annotation_audit)
    with open(OUT / "rejected.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["source_dataset", "path", "reason"], *rejected])
    audit_fields = ["source_dataset", "source_path", "source_split", "source_sample_id", "source_group_id", "file_name",
                    "file_format", "width", "height", "image_mode", "has_alpha", "file_bytes", "file_sha256", "pixel_rgb_sha256",
                    "annotation_count", "status", "reason"]
    with open(OUT / "source_audit.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=audit_fields); w.writeheader(); w.writerows(audit)
    with open(OUT / "data_quality_report.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=audit_fields); w.writeheader(); w.writerows(audit)
    audit_summary = Counter((r["source_dataset"], r["source_split"], r["file_format"],
                             r["width"], r["height"], r["status"], r["reason"]) for r in audit)
    with open(OUT / "source_audit_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["source_dataset", "source_split", "file_format", "width", "height",
                                        "status", "reason", "count"])
        w.writerows([*key, count] for key, count in sorted(audit_summary.items(), key=lambda item: str(item[0])))
    source_files = []
    image_suffixes = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
    for p in sorted(path for path in RAW.glob("**/*")
                    if path.is_file() and path.suffix.lower() not in image_suffixes):
        source_files.append({"source_dataset": p.relative_to(RAW).parts[0],
                             "source_path": p.relative_to(ROOT).as_posix(),
                             "file_role": "source_metadata_or_annotations",
                             "file_bytes": p.stat().st_size,
                             "file_sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    with open(OUT / "source_metadata_audit.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source_dataset", "source_path", "file_role", "file_bytes", "file_sha256"])
        w.writeheader(); w.writerows(source_files)
    with open(OUT / "not_selected.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=audit_fields); w.writeheader()
        w.writerows(r for r in audit if r["status"] == "not_selected")
    vision_fields = ["image_id", "file_name", "split"]
    with open(OUT / "vision_inputs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=vision_fields); w.writeheader()
        w.writerows({k: r[k] for k in vision_fields} for r in rows)
    counts = Counter((r["source_dataset"], r["split"]) for r in rows)
    with open(OUT / "split_summary.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["source_dataset", "split", "count"], *[[*k, v] for k, v in sorted(counts.items())]])
    (OUT / "categories.json").write_text(json.dumps({"categories": CATEGORIES}, indent=2), encoding="utf-8")
    with (RAW / "dataset_registry.csv").open("r", newline="", encoding="utf-8-sig") as registry_file:
        registry_rows = {row["source_dataset"]: row for row in csv.DictReader(registry_file)}
    source_lines = ["source_registry:"]
    for source in sorted({s["source"] for s in samples}):
        metadata = registry_rows.get(source, {})
        source_lines.extend([
            f"  - source_dataset: {json.dumps(source)}",
            f"    source_url: {json.dumps(metadata.get('url_or_id', 'unrecorded'))}",
            f"    version: {json.dumps(metadata.get('version', 'unrecorded'))}",
            f"    license: {json.dumps(metadata.get('license', 'unrecorded'))}",
            f"    attribution: {json.dumps(metadata.get('attribution', 'unrecorded'))}",
            f"    license_url: {json.dumps(metadata.get('license_url', 'unrecorded'))}",
            f"    access_method: {json.dumps(metadata.get('access_method', 'unrecorded'))}",
            f"    storage_location: {json.dumps(metadata.get('storage_location', 'unrecorded'))}",
            f"    storage_policy: {json.dumps(metadata.get('storage_policy', 'unrecorded'))}",
            f"    sharing_policy: {json.dumps(metadata.get('sharing_policy', 'unrecorded'))}",
            f"    source_export_timestamp: {json.dumps(metadata.get('source_export_timestamp', 'unrecorded'))}",
            f"    export_archive_sha256: {json.dumps(metadata.get('export_sha256', 'not-retained'))}",
        ])
    source_tree_entries = [(r["source_path"], r["file_sha256"]) for r in audit if r["file_sha256"]]
    source_tree_entries.extend((r["source_path"], r["file_sha256"]) for r in source_files
                               if r["source_path"] != "data/raw/dataset_registry.csv")
    source_tree_payload = "".join(f"{path}\0{digest}\n" for path, digest in sorted(source_tree_entries))
    source_tree_sha256 = hashlib.sha256(source_tree_payload.encode("utf-8")).hexdigest()
    (OUT / "dataset_info.yaml").write_text(
        f"seed: {SEED}\ncase_policy: case_sensitive\nsplit_group_key: captcha_text\n"
        f"selected: {len(rows)}\naccepted_candidates: {len(candidates)}\n"
        f"not_selected: {len(candidates) - len(rows)}\nrejected: {len(rejected)}\n"
        f"source_tree_sha256: {source_tree_sha256}\nsource_file_count: {len(source_tree_entries)}\n"
        "image_transform: none (source bytes copied; source-specific upstream preprocessing is recorded in source registry)\n"
        "annotation_transform: preserve source label case; recover bib_captcha4/solver_captcha2 case from filename ground truth after case-insensitive annotation parity; sort boxes by horizontal center; clip within 1px tolerance; round bbox to 0.01px\n"
        "selection: deterministic sample seed 42, cap 6500\n"
        "source_checksums: per-image hashes in source_audit.csv; non-image source file hashes in source_metadata_audit.csv\n"
        + "\n".join(source_lines) + "\n", encoding="utf-8")


def main():
    samples, rejected, audit = collect()
    if not samples:
        sys.exit(f"Không có mẫu hợp lệ trong {RAW}. Số mẫu bị loại: {len(rejected)}")
    candidates = list(samples)
    samples = random.Random(SEED).sample(samples, min(6500, len(samples)))
    assign_splits(samples)
    write(samples, rejected, audit, candidates)
    print("Accepted:", len(samples), dict(Counter(s["split"] for s in samples)))
    print("Rejected:", dict(Counter(r[2].split(":")[0] for r in rejected)))


if __name__ == "__main__":
    main()
