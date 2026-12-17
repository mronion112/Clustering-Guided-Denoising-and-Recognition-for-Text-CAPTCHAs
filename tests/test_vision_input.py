import csv
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from clustering_model.encoder.vision_input import iter_vision_samples


class VisionInputTests(unittest.TestCase):
    def test_loads_only_image_metadata_and_rgb_pixels(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image_path = root / "images" / "one.png"
            image_path.parent.mkdir()
            Image.new("L", (3, 2), 128).save(image_path)
            manifest = root / "vision_inputs.csv"
            with manifest.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["image_id", "file_name", "split"])
                writer.writerow(["stable-id", "images/one.png", "train"])

            [sample] = list(iter_vision_samples(manifest, root))
            self.assertEqual((sample.image_id, sample.split), ("stable-id", "train"))
            self.assertEqual(sample.image.mode, "RGB")
            self.assertEqual(sample.image.size, (3, 2))

    def test_rejects_ground_truth_columns(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "vision_inputs.csv"
            manifest.write_text(
                "image_id,file_name,split,captcha_text\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "columns must be exactly"):
                list(iter_vision_samples(manifest, root))

    def test_rejects_paths_outside_canonical_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "vision_inputs.csv"
            manifest.write_text(
                "image_id,file_name,split\nid,../outside.png,train\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "escapes canonical root"):
                list(iter_vision_samples(manifest, root))


if __name__ == "__main__":
    unittest.main()
