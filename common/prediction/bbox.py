"""Chuyển đổi bbox duy nhất giữa COCO xywh và prediction xyxy."""

from __future__ import annotations

import math
from collections.abc import Sequence


def _coordinates(values: Sequence[float], name: str) -> tuple[float, float, float, float]:
    if isinstance(values, (str, bytes)) or len(values) != 4:
        raise ValueError(f"{name} phải gồm đúng 4 tọa độ")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) for value in values):
        raise ValueError(f"{name} phải chứa số hữu hạn")
    return tuple(float(value) for value in values)  # type: ignore[return-value]


def coco_xywh_to_xyxy(bbox: Sequence[float]) -> tuple[float, float, float, float]:
    """Đổi `[x, y, width, height]` sang `[x_min, y_min, x_max, y_max]`."""
    x, y, width, height = _coordinates(bbox, "COCO bbox")
    if x < 0 or y < 0 or width <= 0 or height <= 0:
        raise ValueError("COCO bbox cần x/y không âm và width/height dương")
    return x, y, x + width, y + height


def xyxy_to_coco_xywh(bbox: Sequence[float]) -> tuple[float, float, float, float]:
    """Đổi `[x_min, y_min, x_max, y_max]` sang COCO `[x, y, width, height]`."""
    x_min, y_min, x_max, y_max = _coordinates(bbox, "xyxy bbox")
    if x_min < 0 or y_min < 0 or x_max <= x_min or y_max <= y_min:
        raise ValueError("xyxy bbox cần gốc không âm và x_max/y_max lớn hơn min")
    return x_min, y_min, x_max - x_min, y_max - y_min
