import tempfile
import unittest
from pathlib import Path

from PIL import Image

from data.canonical.audit_near_duplicates import difference_hash


class DifferenceHashTests(unittest.TestCase):
    def test_hash_is_deterministic_and_sensitive_to_contrast_reversal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            dark = Image.new("L", (32, 16), 0)
            light = Image.new("L", (32, 16), 255)
            for x in range(8, 24):
                for y in range(16):
                    dark.putpixel((x, y), 255)
                    light.putpixel((x, y), 0)
            dark_path, light_path = root / "dark.png", root / "light.png"
            dark.save(dark_path)
            light.save(light_path)

            self.assertEqual(difference_hash(dark_path), difference_hash(dark_path))
            self.assertNotEqual(difference_hash(dark_path), difference_hash(light_path))


if __name__ == "__main__":
    unittest.main()
