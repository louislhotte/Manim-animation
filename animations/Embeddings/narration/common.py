"""What the three narration scripts share: where things are, and the film's lines.

The lines are read from the film's source (every string given to ``self.voice`` or
``self.over_card``, scene by scene, in order), so the voice can never say a
sentence the film was not cut for.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

FILM_DIR = Path(__file__).resolve().parents[1]
FILM = FILM_DIR / "embeddings.py"
VOICE_JSON = Path(__file__).resolve().parent / "voice.json"  # timings the film is cut to (committed)
RATE = 24_000  # Kokoro's sample rate


def render_sh(name, default=""):
    m = re.search(rf"^{name}=(.*)$", (FILM_DIR / "render.sh").read_text(), re.M)
    return m.group(1).split("#")[0].strip().strip("\"'") if m else default


def scenes():
    m = re.search(r"^SCENES=\(([^)]*)\)", (FILM_DIR / "render.sh").read_text(), re.M)
    return m.group(1).split()


def _said(body):
    """The strings given to voice() / over_card() inside ``body``, in source order."""
    calls = [
        n for n in ast.walk(body)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("voice", "over_card")
        and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)
    ]  # fmt: skip
    return [c.args[0].value for c in sorted(calls, key=lambda c: (c.lineno, c.col_offset))]


def lines():
    """Every narrated line of the film: ``[{"id", "scene", "text"}, ...]`` in film order."""
    tree = ast.parse(FILM.read_text())
    methods, classes = {}, {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            methods[node.name] = node
        elif isinstance(node, ast.ClassDef):
            classes[node.name] = node
    out = []
    for scene in scenes():
        construct = next(n for n in classes[scene].body if isinstance(n, ast.FunctionDef) and n.name == "construct")
        said = _said(construct)
        for call in ast.walk(construct):  # ... and the scene method that construct() calls
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr in methods:
                said += _said(methods[call.func.attr])
        out += [{"id": f"{scene}-{k + 1}", "scene": scene, "text": text} for k, text in enumerate(said)]
    assert len({ln["text"] for ln in out}) == len(out), "two lines are identical: the film looks them up by text"
    return out


if __name__ == "__main__":
    for ln in lines():
        print(f"{ln['id']:14} {len(ln['text'].split()):3d} words  {ln['text']}")
