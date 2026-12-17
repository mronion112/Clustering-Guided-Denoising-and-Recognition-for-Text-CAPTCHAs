from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RepositoryStructureTests(unittest.TestCase):
    def test_required_module_directories_exist(self) -> None:
        required = (
            "configs",
            "data/raw",
            "data/canonical",
            "data/clustering",
            "data/canonical/images/train",
            "data/canonical/images/valid",
            "data/canonical/images/test",
            "data/canonical/annotations",
            "data/clustering/artifacts",
            "clustering_model/encoder",
            "clustering_model/dimensionality_reduction",
            "clustering_model/algorithms",
            "clustering_model/scripts",
            "clustering_model/tests",
            "traditional_model/models",
            "traditional_model/training",
            "traditional_model/inference",
            "traditional_model/evaluation",
            "traditional_model/tests",
            "clustering_guided_model/shared_backbone",
            "clustering_guided_model/models",
            "clustering_guided_model/cluster_kernels",
            "clustering_guided_model/router",
            "clustering_guided_model/training",
            "clustering_guided_model/inference",
            "clustering_guided_model/evaluation",
            "clustering_guided_model/tests",
            "benchmark/evaluation",
            "benchmark/metrics",
            "benchmark/profiling",
            "benchmark/visualization",
            "benchmark/results",
            "common/schemas",
            "common/data",
            "common/prediction",
            "common/utils",
            ".github/workflows",
        )
        for relative in required:
            with self.subTest(directory=relative):
                self.assertTrue((ROOT / relative).is_dir(), relative)

    def test_all_required_guides_exist(self) -> None:
        guides = (
            "data/GUIDE.md",
            "clustering_model/GUIDE.md",
            "traditional_model/GUIDE.md",
            "clustering_guided_model/GUIDE.md",
            "common/GUIDE.md",
            "benchmark/GUIDE.md",
            ".github/GUIDE.md",
        )
        for relative in guides:
            with self.subTest(guide=relative):
                self.assertTrue((ROOT / relative).is_file(), relative)

    def test_guides_document_required_sections_and_owners(self) -> None:
        required_sections = (
            "## Người phụ trách",
            "## Mục tiêu",
            "## Phụ thuộc",
            "## Input",
            "## Output",
            "## Cấu trúc file",
            "## Cách chạy",
            "## Tiêu chí nghiệm thu",
            "## Lỗi thường gặp",
            "## Việc chưa chốt",
        )
        owners = {
            "data/GUIDE.md": ("Trần Đức Minh",),
            "clustering_model/GUIDE.md": ("Phạm Tuấn Tùng Lâm",),
            "traditional_model/GUIDE.md": ("Nguyễn Hoàng Minh",),
            "clustering_guided_model/GUIDE.md": ("Vũ Minh Hoàng", "Nguyễn Văn Đức"),
            "common/GUIDE.md": ("Nguyễn Hoàng Anh",),
            "benchmark/GUIDE.md": ("Nguyễn Hoàng Anh",),
            ".github/GUIDE.md": ("Nguyễn Quang Vũ Hoàng",),
        }
        for relative, expected_owners in owners.items():
            with self.subTest(guide=relative):
                content = (ROOT / relative).read_text(encoding="utf-8")
                for section in required_sections:
                    self.assertIn(section, content, f"{relative}: missing {section}")
                self.assertTrue(
                    "## Các bước thực hiện" in content or "## Quy trình Phase 2" in content,
                    f"{relative}: missing implementation process section",
                )
                for owner in expected_owners:
                    self.assertIn(owner, content, f"{relative}: missing owner {owner}")

    def test_json_schemas_parse(self) -> None:
        schemas = sorted((ROOT / "common/schemas").glob("*.schema.json"))
        self.assertGreaterEqual(len(schemas), 4)
        for schema_path in schemas:
            with self.subTest(schema=schema_path.name):
                schema = json.loads(schema_path.read_text(encoding="utf-8"))
                self.assertEqual(schema.get("$schema"), "https://json-schema.org/draft/2020-12/schema")
                self.assertEqual(schema.get("type"), "object")

    def test_json_schemas_validate_and_accept_contract_examples(self) -> None:
        try:
            from jsonschema import Draft202012Validator
        except ImportError:
            self.skipTest("jsonschema chưa cài; CI cài từ dependency dev nhẹ")

        schema_dir = ROOT / "common/schemas"
        schemas = {
            path.stem.removesuffix(".schema"): json.loads(path.read_text(encoding="utf-8"))
            for path in schema_dir.glob("*.schema.json")
        }
        for schema in schemas.values():
            Draft202012Validator.check_schema(schema)

        examples = {
            "manifest": {
                "image_id": "sample-1", "file_name": "images/train/a.png", "captcha_text": "a",
                "split": "train", "source_dataset": "source-a", "source_sample_id": "1", "cluster_id": None,
            },
            "categories": {"categories": [{"id": 1, "name": "a"}]},
            "annotation": {
                "images": [{"id": 1, "image_id": "sample-1", "file_name": "a.png", "width": 10, "height": 10}],
                "annotations": [{"id": 1, "image_id": 1, "category_id": 1, "bbox": [0, 0, 5, 5], "area": 25, "iscrowd": 0, "char_index": 0}],
                "categories": [{"id": 1, "name": "a"}],
            },
            "prediction": {
                "image_id": "sample-1", "cluster_id": None, "recognized_text": "a",
                "detections": [{"bbox_xyxy": [0, 0, 5, 5], "character": "a", "category_id": 1, "confidence": 0.9, "char_index": 0}],
                "inference_time_ms": None,
            },
        }
        for name, example in examples.items():
            with self.subTest(schema=name):
                Draft202012Validator(schemas[name]).validate(example)

    def test_yaml_configs_parse_and_use_relative_paths(self) -> None:
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML chưa cài; CI cài từ dependency dev nhẹ")

        configs = sorted((ROOT / "configs").glob("*.yaml"))
        self.assertEqual(
            {path.name for path in configs},
            {"data.yaml", "encoder.yaml", "clustering.yaml", "baseline.yaml", "proposed.yaml", "benchmark.yaml"},
        )

        def check_paths(value: object, location: str) -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    check_paths(child, f"{location}.{key}")
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    check_paths(child, f"{location}[{index}]")
            elif isinstance(value, str) and ("/" in value or value.startswith(".")):
                self.assertFalse(value.startswith("/"), f"absolute path at {location}: {value}")
                self.assertNotIn("..", Path(value).parts, f"parent traversal at {location}: {value}")

        for config_path in configs:
            with self.subTest(config=config_path.name):
                parsed = yaml.safe_load(config_path.read_text(encoding="utf-8"))
                self.assertIsInstance(parsed, dict)
                check_paths(parsed, config_path.name)


if __name__ == "__main__":
    unittest.main()
