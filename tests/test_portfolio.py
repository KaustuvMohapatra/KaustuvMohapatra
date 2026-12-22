import sys
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageSequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_portfolio import validate, ASSETS  # noqa: E402


class PortfolioTests(unittest.TestCase):
    def test_readme_and_assets_validate(self):
        count, total = validate()
        self.assertGreaterEqual(count, 20)
        self.assertLess(total, 6_000_000)

    def test_animations_loop_seamlessly(self):
        gifs = sorted(ASSETS.rglob("*.gif"))
        self.assertGreaterEqual(len(gifs), 4)
        for path in gifs:
            with Image.open(path) as gif:
                frames = [f.convert("RGB") for f in ImageSequence.Iterator(gif)]
            self.assertGreater(len(frames), 1, path.name)
            moved = 0
            for i in range(len(frames)):
                diff = ImageChops.difference(frames[i], frames[(i + 1) % len(frames)]).convert("L")
                changed = sum(diff.histogram()[9:]) / (diff.width * diff.height)
                moved += changed > 0
                self.assertLess(changed, 0.08, f"{path.name}: frame {i} changes {changed:.1%} of pixels")
            self.assertGreater(moved, 1, f"{path.name} barely animates")

    def test_stills_match_first_frame(self):
        for path in sorted(ASSETS.rglob("*-animated.gif")):
            still_path = path.with_name(path.name.replace("-animated.gif", "-static.png"))
            self.assertTrue(still_path.is_file(), f"Missing static fallback for {path.name}")
            with Image.open(path) as gif, Image.open(still_path) as still:
                diff = ImageChops.difference(gif.convert("RGB"), still.convert("RGB")).convert("L")
                # Allow small GIF palette quantization variance
                self.assertLess(sum(diff.histogram()[28:]), 0.02 * diff.width * diff.height, path.name)


if __name__ == "__main__":
    unittest.main()
