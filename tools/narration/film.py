"""film.py: where a narrated film keeps its pieces, read from its own folder.

Every step of the voice-over takes the film's folder as its first argument and finds
the rest here: the film's module, its scenes (from ``render.sh``), its media folder,
and ``narration/config.json``::

    {"voice": "af_heart", "speed": 0.95,          # Kokoro voice and pace
     "card_start": {"Intro": 1.8},                # a line over a title card starts here
     "spoken": {"ångströms": "angstroms"},        # how a word is handed to the voice
     "numbers": {"134": "one hundred thirty four"},  # how a recogniser writes a number
     "subtitles": false,                          # true: place.py also writes a .srt (off by default)
     "title": "AlphaFold (narrated)"}

What the steps write: ``narration/cues.json`` (lines and cue times), ``voice.json``
(the rhythm of the recorded voice, which the film follows through
``manimx.load_voice``), ``placement.json``, ``heard.json``; the takes and the
narrated film under ``media/``.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path


class Film:
    def __init__(self, folder):
        self.dir = Path(folder).resolve()
        text = (self.dir / "render.sh").read_text()

        def var(name):
            m = re.search(rf"^{name}=(.*)$", text, re.M)
            return m.group(1).split("#")[0].strip().strip("\"'") if m else ""

        self.file = var("FILE")
        self.module = self.file[:-3]
        self.film_class = var("FILM")
        self.scenes = re.search(r"^SCENES=\(([^)]*)\)", text, re.M).group(1).split()
        self.narr = self.dir / "narration"
        cfg = self.narr / "config.json"
        self.cfg = json.loads(cfg.read_text()) if cfg.exists() else {}
        self.media = Path(os.environ.get("MX_MEDIA_DIR") or self.dir / "media")
        self.stitched_name = self.film_class.split(":")[-1] or self.dir.name

    def clips(self, res="1080p60"):
        return self.media / "videos" / self.module / res

    def video(self, res="1080p60"):
        return self.media / f"{self.stitched_name}_{res}.mp4"

    def narrated(self, res="1080p60"):
        return f"{self.dir.name}_{res}-narrated"
