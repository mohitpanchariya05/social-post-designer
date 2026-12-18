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


class TestDesignerV2(unittest.TestCase):
    def test_templates_and_gradient(self):
        for template in designer.TEMPLATES:
            img = designer.design("instagram", "A Test Title", "Subtitle here",
                                  "@brand", template=template, gradient_to="#111827")
            self.assertEqual(img.size, (1080, 1080), template)
        grad = designer.gradient_image(50, 100, "#000000", "#FFFFFF")
        self.assertEqual(grad.getpixel((0, 0)), (0, 0, 0))
        self.assertEqual(grad.getpixel((0, 99)), (255, 255, 255))
        with self.assertRaises(ValueError):
            designer.design("instagram", "T", template="fancy")

    def test_brand_kit_and_batch(self):
        import tempfile
        root = Path(__file__).resolve().parent.parent
        brand = designer.load_brand_kit(root / "examples" / "brand-kit.json")
        self.assertEqual(brand["handle"], "@vectorinsightglobal")
        rows = designer.load_batch(root / "examples" / "batch.csv")
        self.assertEqual(len(rows), 5)
        with tempfile.TemporaryDirectory() as tmp:
            written = designer.run_batch(rows, Path(tmp), brand)
            self.assertEqual(len(written), 5)
            self.assertTrue(all(p.exists() and p.stat().st_size > 0 for p in written))
