"""Evolution Lab, a four-part film drawn directly from the Python simulation."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / "output/demo"
SHOTS = ROOT / "shots"
SCRIPT = Path(__file__).parent / "narration/cues.json"
FPS = 60
SIZE = 1920, 1080
WIDTH, HEIGHT = SIZE
CUTS = (0, 25, 47, 66, 84, 101, 119)
ACTS = (("Introduction", 1), ("Ecosystem rules", 4), ("Experiments", 2), ("Results", 4))
