import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import designer


class TestDesigner(unittest.TestCase):
    def test_hex_to_rgb(self):
        self.assertEqual(designer.hex_to_rgb("#6C3CE9"), (108, 60, 233))
        self.assertEqual(designer.hex_to_rgb("#fff"), (255, 255, 255))
        with self.assertRaises(ValueError):
            designer.hex_to_rgb("purple")

    def test_presets_and_render(self):
        for preset, size in designer.PRESETS.items():
            img = designer.design(preset, "Test Title Here", "A subtitle", "@brand")
            self.assertEqual(img.size, size, preset)
            self.assertEqual(img.mode, "RGB")


if __name__ == "__main__":
    unittest.main()
