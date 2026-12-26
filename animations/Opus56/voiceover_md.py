"""voiceover_md.py: the film's script as a narrator would want it, in VOICEOVER.md.

    python3 voiceover_md.py

For every line: when it starts in the film, the line with its delivery cue (in brackets) and
its phonetic spellings (in parentheses), and the silence that follows it, measured in the
film as it is cut: ``[beat]`` under 1.2 s, ``[pause Ns]`` above. Reads ``SCRIPT`` from
``opus56.py`` (without importing it: no Manim needed), ``narration/cues.json`` (when each
line starts) and ``narration/voice.json`` (how long the voice takes to say it).
Writes no subtitle file: the film has none.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLES = {"Intro": "Title card", "Scores": "How much better?", "Cost": "At what cost?", "Engineer": "Can it engineer?",
          "Computer": "Can it use a computer?", "Pictures": "What can it make?", "Sonnet": "And Sonnet 5.6?",
          "Block": "What will it not do?", "Close": "The last chart", "Outro": "End card"}


def said(line):
    text = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", line)
    return re.sub(r"\s+([.,?!])", r"\1", re.sub(r"\s+", " ", text)).strip()


def clock(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main():
    src = (HERE / "opus56.py").read_text()
    script = ast.literal_eval(re.search(r"^SCRIPT = (\{.*?^\})", src, re.S | re.M).group(1))
    by_text = {said(v): v for v in script.values()}
    cues = json.loads((HERE / "narration" / "cues.json").read_text())
    voice = json.loads((HERE / "narration" / "voice.json").read_text())
    lead, takes = voice["lead_in"], voice["lines"]
    words = sum(len(t.split()) for t in takes)
    inside = sum(v["length"] for v in takes.values())
    out, t0, spans = [], 0.0, 0.0
    for scene in cues["scenes"]:
        lines = scene["lines"]
        out.append(f"\n## {TITLES[scene['scene']]} ({clock(t0)})\n")
        for k, ln in enumerate(lines):
            start = t0 + ln["t0"] + lead
            end = start + takes[ln["text"]]["length"]
            out.append(f"`{clock(start)}` {by_text[ln['text']]}")
            if k + 1 < len(lines):
                gap = t0 + lines[k + 1]["t0"] + lead - end
                out.append("[beat]" if gap < 1.2 else f"[pause {gap:.0f}s]")
        if lines:
            spans += t0 + lines[-1]["t0"] + lead + takes[lines[-1]["text"]]["length"] - (t0 + lines[0]["t0"] + lead)
        t0 += scene["length"]
    head = [
        "# Opus 5.6 is available. I am impressed: the voice-over",
        "",
        f"{len(takes)} lines, {words} words, {clock(t0)} of film. Said at {words / inside * 60:.0f} words a minute inside the lines, "
        f"{words / spans * 60:.0f} counting the beats between them.",
        "",
        "In brackets: a delivery cue where the tone turns. In parentheses: how to say a name. Neither is read aloud.",
        "`[beat]` and `[pause Ns]` are the silences the film really leaves after a line (the picture is moving in them).",
        "Numbers are spelled out as they are said. Written by `voiceover_md.py` from `opus56.py` and the film's timing.",
    ]
    (HERE / "VOICEOVER.md").write_text("\n".join(head + out) + "\n")
    print(f"VOICEOVER.md: {len(takes)} lines, {words} words, {clock(t0)}")


if __name__ == "__main__":
    main()
