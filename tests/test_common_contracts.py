from __future__ import annotations

import math
import unittest

from common.data.validation import (
    validate_annotation_document,
    validate_ground_truth_parity,
    validate_manifest_record,
    validate_prediction_coverage,
    validate_prediction_record,
)
from common.prediction.bbox import coco_xywh_to_xyxy, xyxy_to_coco_xywh


class BboxConversionTests(unittest.TestCase):
    def test_coco_to_xyxy_and_round_trip(self) -> None:
        self.assertEqual(coco_xywh_to_xyxy([10, 15, 20, 40]), (10.0, 15.0, 30.0, 55.0))
        self.assertEqual(xyxy_to_coco_xywh([10, 15, 30, 55]), (10.0, 15.0, 20.0, 40.0))

    def test_zero_origin_is_valid(self) -> None:
        self.assertEqual(coco_xywh_to_xyxy([0, 0, 1, 1]), (0.0, 0.0, 1.0, 1.0))
        self.assertEqual(xyxy_to_coco_xywh([0, 0, 1, 1]), (0.0, 0.0, 1.0, 1.0))

    def test_rejects_degenerate_or_negative_boxes(self) -> None:
        for box in ([0, 0, 0, 2], [0, 0, 2, -1], [-1, 0, 2, 2]):
            with self.subTest(box=box), self.assertRaises(ValueError):
                coco_xywh_to_xyxy(box)
        for box in ([1, 1, 1, 4], [0, 0, 2, 0], [-1, 0, 2, 2]):
            with self.subTest(box=box), self.assertRaises(ValueError):
                xyxy_to_coco_xywh(box)

    def test_rejects_wrong_arity_and_non_finite_values(self) -> None:
        with self.assertRaises(ValueError):
            coco_xywh_to_xyxy([1, 2, 3])
        with self.assertRaises(ValueError):
            xyxy_to_coco_xywh([0, 0, math.inf, 2])


class ContractValidationTests(unittest.TestCase):
    def test_valid_manifest_record(self) -> None:
        validate_manifest_record(
            {
                "image_id": "sample_000001",
                "file_name": "images/train/sample.png",
                "captcha_text": "aB7",
                "split": "train",
                "source_dataset": "source-a",
                "source_sample_id": "42",
                "cluster_id": None,
            }
        )

    def test_manifest_rejects_absolute_paths_and_unknown_splits(self) -> None:
        row = {
            "image_id": "sample-1",
            "file_name": "/tmp/sample.png",
            "captcha_text": "a",
            "split": "train",
            "source_dataset": "source-a",
            "source_sample_id": "1",
            "cluster_id": None,
        }
        with self.assertRaisesRegex(ValueError, "đường dẫn"):
            validate_manifest_record(row)
        row["file_name"] = "images/sample.png"
        row["split"] = "validation"
        with self.assertRaisesRegex(ValueError, "split"):
            validate_manifest_record(row)

    def test_valid_annotation_document_and_bounds(self) -> None:
        document = {
            "images": [{"id": 1, "image_id": "sample-1", "file_name": "sample.png", "width": 20, "height": 30}],
            "annotations": [
                {"id": 1, "image_id": 1, "category_id": 1, "bbox": [0, 0, 10, 20], "area": 200, "iscrowd": 0, "char_index": 0}
            ],
            "categories": [{"id": 1, "name": "a"}],
        }
        validate_annotation_document(document)
        document["annotations"][0]["bbox"] = [0, 0, 21, 20]
        with self.assertRaisesRegex(ValueError, "vượt ra ngoài"):
            validate_annotation_document(document)

    def test_valid_empty_and_nonempty_predictions(self) -> None:
        validate_prediction_record(
            {"image_id": "empty", "cluster_id": None, "recognized_text": "", "detections": [], "inference_time_ms": None}
        )
        validate_prediction_record(
            {
                "image_id": "sample-1",
                "cluster_id": 2,
                "recognized_text": "a",
                "detections": [{"bbox_xyxy": [0, 0, 5, 9], "character": "a", "category_id": 1, "confidence": 0.8, "char_index": 0}],
                "inference_time_ms": 12.5,
            }
        )

    def test_prediction_requires_consistent_text_order_and_confidence(self) -> None:
        record = {
            "image_id": "sample-1",
            "cluster_id": None,
            "recognized_text": "b",
            "detections": [{"bbox_xyxy": [0, 0, 5, 9], "character": "a", "category_id": 1, "confidence": 0.8, "char_index": 0}],
            "inference_time_ms": 1,
        }
        with self.assertRaisesRegex(ValueError, "phải nối"):
            validate_prediction_record(record)
        record["recognized_text"] = "a"
        record["detections"][0]["confidence"] = 1.1
        with self.assertRaisesRegex(ValueError, "confidence"):
            validate_prediction_record(record)

    def test_prediction_coverage_requires_exact_unique_test_ids(self) -> None:
        validate_prediction_coverage(["one", "two"], [{"image_id": "two"}, {"image_id": "one"}])
        with self.assertRaisesRegex(ValueError, "thiếu"):
            validate_prediction_coverage(["one", "two"], [{"image_id": "one"}])
        with self.assertRaisesRegex(ValueError, "trùng"):
            validate_prediction_coverage(["one"], [{"image_id": "one"}, {"image_id": "one"}])

    def test_ground_truth_parity_checks_ids_and_text(self) -> None:
        reference = {"one": "aB7", "two": "x"}
        validate_ground_truth_parity(reference, {"two": "x", "one": "aB7"})
        with self.assertRaisesRegex(ValueError, "text_khác"):
            validate_ground_truth_parity(reference, {"one": "aB8", "two": "x"})
        with self.assertRaisesRegex(ValueError, "thiếu"):
            validate_ground_truth_parity(reference, {"one": "aB7"})


if __name__ == "__main__":
    unittest.main()
