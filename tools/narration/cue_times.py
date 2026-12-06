"""cue_times.py: what a narrated film says, and when each of its pictures lands.

The film waits for its narrator: ``cue("phrase")`` holds a picture back until a word,
``span("phrase")`` stretches a motion until one. This plays every scene without
writing a video (tiny frames at 60 frames a second, so the clock is the film's) and
writes down, for each line (``tell``, ``voice``, ``over_card``), its words, when it
starts, and when each of its cues really lands (a cue can be late: the motion before
it may not be over). ``speak.py`` says the lines it finds here; ``place.py`` puts
every word a third of a second after its picture.

It does not touch the film: it wraps five methods of the film's ``_Common`` class.

    ~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/AlphaFold
    ~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/AlphaFold Test

Run it again whenever the film's timing changes, including after ``speak.py``: the
film is cut to its voice (``voice.json``).
"""

from __future__ import annotations

import importlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from film import Film  # noqa: E402

FPS = 60
lines: list[dict] = []  # of the scene being played


def _line(scene, vo, t0):
    lines.append({"t0": round(t0, 4), "text": vo, "anchors": []})


def _anchor(scene, kind, phrase, lead, t):
    vo = scene._vo
    lines[-1]["anchors"].append(
        {
            "kind": kind,  # cue: the picture starts to change; span: a motion ends
            "phrase": phrase,
            "word": len(vo[: vo.index(phrase)].split()),  # index of its first word
            "t": round(t, 4),
            "lead": lead,  # the picture is meant to come this long before the word
        }
    )


def wrap(base):
    _tell, _voice, _cue, _span, _over = base.tell, base.voice, base.cue, base.span, base.over_card

    def tell(self, caption, vo, **kw):
        out = _tell(self, caption, vo, **kw)
        _line(self, vo, self._vo_t0)
        return out

    def voice(self, vo, at=0.0):
        out = _voice(self, vo, at)
        _line(self, vo, self._vo_t0)
        return out

    def over_card(self, vo):
        _line(self, vo, self.renderer.time)
        return _over(self, vo)

    def cue(self, phrase, lead=0.3, ambient=None):
        _cue(self, phrase, lead=lead, ambient=ambient)
        _anchor(self, "cue", phrase, lead, self.renderer.time)

    def span(self, phrase=None, floor=0.5, lead=0.3, cap=None):
        rt = _span(self, phrase, floor=floor, lead=lead, cap=cap)
        if phrase:
            _anchor(self, "span", phrase, lead, self.renderer.time + rt)
        return rt

    base.tell, base.voice, base.cue, base.span, base.over_card = tell, voice, cue, span, over_card


def main():
    film = Film(sys.argv[1])
    todo = sys.argv[2:] or film.scenes
    sys.path[:0] = [str(film.dir), str(film.dir.parents[1])]
    from manim import tempconfig

    mod = importlib.import_module(film.module)
    base = mod._Common
    assert not base.pace.quick, "run at the real pace (unset the film's _QUICK / MX_QUICK)"
    wrap(base)
    assert set(todo) <= set(film.scenes), f"scenes are {film.scenes}"
    path = film.narr / "cues.json"
    film.narr.mkdir(exist_ok=True)
    old = {s["scene"]: s for s in json.loads(path.read_text())["scenes"]} if path.exists() else {}
    out = {"fps": FPS, "wps": base.WPS, "voiced": base.VOICE is not None, "scenes": []}
    with tempfile.TemporaryDirectory() as tmp:
        for name in film.scenes:
            if name not in todo:
                out["scenes"].append(old[name])
                continue
            lines.clear()
            with tempconfig({"pixel_width": 256, "pixel_height": 144, "frame_rate": FPS, "dry_run": True,
                             "disable_caching": True, "media_dir": tmp, "verbosity": "ERROR",
                             "progress_bar": "none"}):  # fmt: skip
                scene = getattr(mod, name)()
                scene.render()
                length = scene.renderer.time
            out["scenes"].append({"scene": name, "length": round(length, 4), "lines": [dict(ln) for ln in lines]})
            n_cues = sum(len(ln["anchors"]) for ln in lines)
            print(f"{name:9s} {length:7.2f} s  {len(lines)} lines, {n_cues} cues", flush=True)
    path.write_text(json.dumps(out, indent=1) + "\n")
    total = sum(s["length"] for s in out["scenes"])
    print(f"film {total:.2f} s -> {path}")


if __name__ == "__main__":
    main()
