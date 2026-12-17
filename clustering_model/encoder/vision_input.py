"""Label-free image input contract for visual embedding and clustering."""

import csv
from pathlib import Path
from typing import Iterator, NamedTuple

from PIL import Image


class VisionSample(NamedTuple):
    image_id: str
    split: str
    image: Image.Image


_COLUMNS = ("image_id", "file_name", "split")
_SPLITS = {"train", "valid", "test"}


def iter_vision_samples(
    manifest_path: str | Path,
    canonical_root: str | Path,
) -> Iterator[VisionSample]:
    """Yield only stable ID, split, and RGB pixels from the label-free input CSV.

    Ground-truth manifest and annotation files are never opened by this loader.
    Each yielded image is detached from its file and can be closed by the caller.
    """
    manifest_path = Path(manifest_path)
    root = Path(canonical_root).resolve()
    seen_ids: set[str] = set()

    with manifest_path.open("r", newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != _COLUMNS:
            raise ValueError(f"vision input columns must be exactly {_COLUMNS}")
        for line, row in enumerate(reader, start=2):
            image_id, relative_path, split = (row.get(k, "").strip() for k in _COLUMNS)
            if not image_id or not relative_path:
                raise ValueError(f"empty image_id/file_name at line {line}")
            if image_id in seen_ids:
                raise ValueError(f"duplicate image_id {image_id!r} at line {line}")
            if split not in _SPLITS:
                raise ValueError(f"invalid split {split!r} at line {line}")
            seen_ids.add(image_id)

            image_path = (root / relative_path).resolve()
            if not image_path.is_relative_to(root):
                raise ValueError(f"image path escapes canonical root at line {line}")
            with Image.open(image_path) as source:
                source.load()
                rgb = source.convert("RGB")
            yield VisionSample(image_id=image_id, split=split, image=rgb)
