"""Kiểm tra lightweight cho manifest, annotation và prediction contracts."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from pathlib import PurePosixPath
from typing import Any


def _fail(path: str, message: str) -> None:
    raise ValueError(f"{path}: {message}")


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _nonempty_string(record: Mapping[str, Any], key: str, path: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        _fail(f"{path}.{key}", "phải là chuỗi không rỗng")
    return value


def _relative_file_name(value: Any, path: str) -> None:
    if not isinstance(value, str) or not value.strip():
        _fail(path, "phải là đường dẫn tương đối không rỗng")
    normalized = value.replace("\\", "/")
    candidate = PurePosixPath(normalized)
    if not candidate.parts or candidate.is_absolute() or ".." in candidate.parts or ":" in candidate.parts[0]:
        _fail(path, "không được là đường dẫn tuyệt đối hoặc thoát khỏi data root")


def _bbox(values: Any, path: str, *, xyxy: bool) -> tuple[float, float, float, float]:
    if not isinstance(values, Sequence) or isinstance(values, (str, bytes)) or len(values) != 4:
        _fail(path, "phải gồm đúng 4 tọa độ")
    if not all(_is_number(value) for value in values):
        _fail(path, "tọa độ phải là số hữu hạn")
    a, b, c, d = (float(value) for value in values)
    if a < 0 or b < 0:
        _fail(path, "tọa độ gốc không được âm")
    if (c <= a or d <= b) if xyxy else (c <= 0 or d <= 0):
        _fail(path, "box phải có chiều rộng và chiều cao dương")
    return a, b, c, d


def validate_manifest_record(record: Mapping[str, Any]) -> None:
    """Validate một manifest row đã chuyển từ CSV sang Python mapping."""
    if not isinstance(record, Mapping):
        _fail("manifest", "mỗi record phải là object/mapping")
    for key in ("image_id", "file_name", "captcha_text", "source_dataset", "source_sample_id"):
        _nonempty_string(record, key, "manifest")
    _relative_file_name(record["file_name"], "manifest.file_name")
    if record.get("split") not in {"train", "valid", "test"}:
        _fail("manifest.split", "chỉ chấp nhận train, valid hoặc test")
    cluster_id = record.get("cluster_id")
    if cluster_id is not None and (not _is_int(cluster_id) or cluster_id < 0):
        _fail("manifest.cluster_id", "phải là null hoặc số nguyên không âm")


def validate_annotation_document(document: Mapping[str, Any]) -> None:
    """Validate các invariant quan trọng của COCO JSON mở rộng của dự án."""
    if not isinstance(document, Mapping):
        _fail("annotation", "document phải là object/mapping")
    for key in ("images", "annotations", "categories"):
        if not isinstance(document.get(key), list):
            _fail(f"annotation.{key}", "phải là danh sách")

    image_by_id: dict[int, Mapping[str, Any]] = {}
    stable_image_ids: set[str] = set()
    for index, image in enumerate(document["images"]):
        path = f"annotation.images[{index}]"
        if not isinstance(image, Mapping):
            _fail(path, "phải là object")
        numeric_id = image.get("id")
        if not _is_int(numeric_id) or numeric_id < 0:
            _fail(f"{path}.id", "phải là số nguyên không âm theo COCO")
        if numeric_id in image_by_id:
            _fail(f"{path}.id", "ID bị trùng")
        image_by_id[numeric_id] = image
        stable_id = _nonempty_string(image, "image_id", path)
        if stable_id in stable_image_ids:
            _fail(f"{path}.image_id", "khóa manifest bị trùng")
        stable_image_ids.add(stable_id)
        _relative_file_name(image.get("file_name"), f"{path}.file_name")
        for dimension in ("width", "height"):
            value = image.get(dimension)
            if not _is_int(value) or value <= 0:
                _fail(f"{path}.{dimension}", "phải là số nguyên dương")

    category_ids: set[int] = set()
    category_names: set[str] = set()
    for index, category in enumerate(document["categories"]):
        path = f"annotation.categories[{index}]"
        if not isinstance(category, Mapping):
            _fail(path, "phải là object")
        category_id = category.get("id")
        if not _is_int(category_id) or category_id < 0 or category_id in category_ids:
            _fail(f"{path}.id", "phải là số nguyên không âm và duy nhất")
        category_ids.add(category_id)
        name = _nonempty_string(category, "name", path)
        if name in category_names:
            _fail(f"{path}.name", "tên category bị trùng")
        category_names.add(name)

    annotation_ids: set[int] = set()
    char_indices_by_image: dict[int, set[int]] = {}
    for index, annotation in enumerate(document["annotations"]):
        path = f"annotation.annotations[{index}]"
        if not isinstance(annotation, Mapping):
            _fail(path, "phải là object")
        annotation_id = annotation.get("id")
        if not _is_int(annotation_id) or annotation_id < 0 or annotation_id in annotation_ids:
            _fail(f"{path}.id", "phải là số nguyên không âm và duy nhất")
        annotation_ids.add(annotation_id)
        image_id = annotation.get("image_id")
        if not _is_int(image_id) or image_id not in image_by_id:
            _fail(f"{path}.image_id", "không tham chiếu tới images[].id")
        category_id = annotation.get("category_id")
        if not _is_int(category_id) or category_id not in category_ids:
            _fail(f"{path}.category_id", "không tham chiếu tới categories[].id")
        x, y, width, height = _bbox(annotation.get("bbox"), f"{path}.bbox", xyxy=False)
        image = image_by_id[image_id]
        if x + width > image["width"] + 1e-6 or y + height > image["height"] + 1e-6:
            _fail(f"{path}.bbox", "box vượt ra ngoài kích thước ảnh gốc")
        area = annotation.get("area")
        if not _is_number(area) or area <= 0:
            _fail(f"{path}.area", "phải là số hữu hạn dương")
        iscrowd = annotation.get("iscrowd")
        if not _is_int(iscrowd) or iscrowd != 0:
            _fail(f"{path}.iscrowd", "phải bằng 0 cho annotation ký tự")
        char_index = annotation.get("char_index")
        if not _is_int(char_index) or char_index < 0:
            _fail(f"{path}.char_index", "phải là số nguyên không âm")
        seen_indices = char_indices_by_image.setdefault(image_id, set())
        if char_index in seen_indices:
            _fail(f"{path}.char_index", "bị trùng trong cùng một ảnh")
        seen_indices.add(char_index)


def validate_prediction_record(record: Mapping[str, Any]) -> None:
    """Validate một prediction per-image theo common prediction contract."""
    if not isinstance(record, Mapping):
        _fail("prediction", "record phải là object/mapping")
    _nonempty_string(record, "image_id", "prediction")
    cluster_id = record.get("cluster_id")
    if cluster_id is not None and (not _is_int(cluster_id) or cluster_id < 0):
        _fail("prediction.cluster_id", "phải là null hoặc số nguyên không âm")
    recognized_text = record.get("recognized_text")
    if not isinstance(recognized_text, str):
        _fail("prediction.recognized_text", "phải là chuỗi")
    detections = record.get("detections")
    if not isinstance(detections, list):
        _fail("prediction.detections", "phải là danh sách")
    inference_time = record.get("inference_time_ms")
    if inference_time is not None and (not _is_number(inference_time) or inference_time < 0):
        _fail("prediction.inference_time_ms", "phải là null hoặc số hữu hạn không âm")

    seen_indices: list[int] = []
    characters: list[str] = []
    for index, detection in enumerate(detections):
        path = f"prediction.detections[{index}]"
        if not isinstance(detection, Mapping):
            _fail(path, "phải là object")
        _bbox(detection.get("bbox_xyxy"), f"{path}.bbox_xyxy", xyxy=True)
        character = detection.get("character")
        if not isinstance(character, str) or len(character) != 1:
            _fail(f"{path}.character", "hiện phải là đúng một Unicode code point")
        characters.append(character)
        category_id = detection.get("category_id")
        if not _is_int(category_id) or category_id < 0:
            _fail(f"{path}.category_id", "phải là số nguyên không âm")
        confidence = detection.get("confidence")
        if not _is_number(confidence) or not 0 <= confidence <= 1:
            _fail(f"{path}.confidence", "phải là số hữu hạn trong [0, 1]")
        char_index = detection.get("char_index")
        if not _is_int(char_index) or char_index < 0:
            _fail(f"{path}.char_index", "phải là số nguyên không âm")
        seen_indices.append(char_index)

    if seen_indices != list(range(len(detections))):
        _fail("prediction.detections.char_index", "phải liên tiếp từ 0 và theo thứ tự xuất hiện")
    if recognized_text != "".join(characters):
        _fail("prediction.recognized_text", "phải nối từ detections theo char_index")


def validate_prediction_coverage(
    expected_image_ids: Sequence[str],
    prediction_records: Sequence[Mapping[str, Any]],
    *,
    model_name: str = "model",
) -> None:
    """Fail nếu predictions thiếu/thừa/trùng image_id so với test ID list."""
    if isinstance(expected_image_ids, (str, bytes)):
        _fail("expected_image_ids", "phải là danh sách ID, không phải chuỗi")
    if any(not isinstance(image_id, str) or not image_id.strip() for image_id in expected_image_ids):
        _fail("expected_image_ids", "mọi ID phải là chuỗi không rỗng")
    expected = set(expected_image_ids)
    if len(expected) != len(expected_image_ids):
        _fail("expected_image_ids", "danh sách test ID chứa giá trị trùng")

    predicted_ids: list[str] = []
    for index, record in enumerate(prediction_records):
        if not isinstance(record, Mapping):
            _fail(f"{model_name}.predictions[{index}]", "phải là object/mapping")
        predicted_ids.append(_nonempty_string(record, "image_id", f"{model_name}.predictions[{index}]"))
    if len(set(predicted_ids)) != len(predicted_ids):
        _fail(f"{model_name}.predictions", "image_id bị trùng")

    predicted = set(predicted_ids)
    missing = sorted(expected - predicted)
    unexpected = sorted(predicted - expected)
    if missing or unexpected:
        _fail(
            f"{model_name}.predictions",
            f"ID không khớp test set; thiếu={missing}, dư={unexpected}",
        )


def validate_ground_truth_parity(
    reference_ground_truth: Mapping[str, str],
    candidate_ground_truth: Mapping[str, str],
) -> None:
    """Fail nếu hai ground-truth maps không trùng ID hoặc text."""
    if not isinstance(reference_ground_truth, Mapping) or not isinstance(candidate_ground_truth, Mapping):
        _fail("ground_truth", "cả hai ground truth phải là mapping image_id → captcha_text")
    for label, truth in (("reference", reference_ground_truth), ("candidate", candidate_ground_truth)):
        for image_id, text in truth.items():
            if not isinstance(image_id, str) or not image_id.strip():
                _fail(f"ground_truth.{label}", "image_id phải là chuỗi không rỗng")
            if not isinstance(text, str):
                _fail(f"ground_truth.{label}[{image_id}]", "captcha_text phải là chuỗi")

    reference_ids = set(reference_ground_truth)
    candidate_ids = set(candidate_ground_truth)
    missing = sorted(reference_ids - candidate_ids)
    unexpected = sorted(candidate_ids - reference_ids)
    mismatched = sorted(
        image_id
        for image_id in reference_ids & candidate_ids
        if reference_ground_truth[image_id] != candidate_ground_truth[image_id]
    )
    if missing or unexpected or mismatched:
        _fail(
            "ground_truth",
            f"không tương đương; thiếu={missing}, dư={unexpected}, text_khác={mismatched}",
        )
