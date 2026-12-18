"""Extract label-free DINOv2 image embeddings for visual clustering."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from torchvision import transforms
from torchvision.transforms import InterpolationMode

from clustering_model.encoder.vision_input import iter_vision_samples


MODEL_NAMES = ("dinov2_vits14", "dinov2_vitb14")
IMAGE_SIZE = 224
BATCH_SIZE = 32
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vision-inputs", type=Path, default=Path("data/canonical/vision_inputs.csv"))
    parser.add_argument("--canonical-root", type=Path, default=Path("data/canonical"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/clustering/artifacts/dinov2_vits14_cls.npz"),
    )
    parser.add_argument("--model", choices=MODEL_NAMES, default="dinov2_vits14")
    parser.add_argument("--pooling", choices=("cls", "mean_patch", "cls_and_mean_patch"), default="cls")
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    parser.add_argument("--device", default="auto", help="auto, cpu, cuda, or a torch device string")
    return parser.parse_args()


def state_dict_sha256(model: torch.nn.Module) -> str:
    digest = hashlib.sha256()
    for name, tensor in model.state_dict().items():
        digest.update(name.encode("utf-8"))
        digest.update(tensor.detach().cpu().contiguous().numpy().tobytes())
    return digest.hexdigest()


def select_device(value: str) -> torch.device:
    if value == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device = torch.device(value)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested, but it is not available")
    return device


def main() -> None:
    args = parse_args()
    if args.batch_size < 1:
        raise ValueError("--batch-size must be positive")
    if not args.vision_inputs.is_file():
        raise FileNotFoundError(args.vision_inputs)

    device = select_device(args.device)
    model = torch.hub.load("facebookresearch/dinov2", args.model, trust_repo=True)
    model.eval().to(device)
    weight_hash = state_dict_sha256(model)

    preprocess = transforms.Compose(
        [
            transforms.Resize(
                (IMAGE_SIZE, IMAGE_SIZE),
                interpolation=InterpolationMode.BICUBIC,
                antialias=True,
            ),
            transforms.ToTensor(),
            transforms.Normalize(mean=MEAN, std=STD),
        ]
    )

    image_ids: list[str] = []
    splits: list[str] = []
    vectors: list[np.ndarray] = []
    pending_tensors: list[torch.Tensor] = []
    pending_samples: list[tuple[str, str]] = []

    def encode_pending() -> None:
        if not pending_tensors:
            return
        batch = torch.stack(pending_tensors).to(device)
        with torch.inference_mode():
            features = model.forward_features(batch)
            cls = features["x_norm_clstoken"]
            patches = features["x_norm_patchtokens"].mean(dim=1)
            if args.pooling == "cls":
                embedding = cls
            elif args.pooling == "mean_patch":
                embedding = patches
            else:
                embedding = torch.cat((cls, patches), dim=1)
        vectors.extend(embedding.float().cpu().numpy())
        image_ids.extend(image_id for image_id, _ in pending_samples)
        splits.extend(split for _, split in pending_samples)
        pending_tensors.clear()
        pending_samples.clear()

    for sample in iter_vision_samples(args.vision_inputs, args.canonical_root):
        try:
            pending_tensors.append(preprocess(sample.image))
        finally:
            sample.image.close()
        pending_samples.append((sample.image_id, sample.split))
        if len(pending_tensors) == args.batch_size:
            encode_pending()
    encode_pending()

    if not vectors:
        raise ValueError("no images were found in the label-free vision input")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    embeddings = np.asarray(vectors, dtype=np.float32)
    np.savez_compressed(
        args.output,
        image_ids=np.asarray(image_ids, dtype=np.str_),
        splits=np.asarray(splits, dtype=np.str_),
        embeddings=embeddings,
    )
    metadata = {
        "model": args.model,
        "repository": "https://github.com/facebookresearch/dinov2",
        "weights_sha256": weight_hash,
        "pooling": args.pooling,
        "embedding_dimension": int(embeddings.shape[1]),
        "input_size": [IMAGE_SIZE, IMAGE_SIZE],
        "resize": "bicubic exact square resize; canonical source is preserved",
        "normalization_mean": MEAN,
        "normalization_std": STD,
        "batch_size": args.batch_size,
        "device": str(device),
        "image_count": len(image_ids),
        "torch_version": torch.__version__,
        "numpy_version": np.__version__,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "vision_inputs": str(args.vision_inputs),
        "canonical_root": str(args.canonical_root),
        "output_order": "row i in embeddings matches image_ids[i] and splits[i]",
    }
    args.output.with_suffix(".json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(f"Saved {len(image_ids)} embeddings ({embeddings.shape[1]} dimensions) to {args.output}")


if __name__ == "__main__":
    main()
