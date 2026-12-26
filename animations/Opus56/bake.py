"""bake.py: every fact of the film, read from Anthropic's own pages, into ``facts.json``.

    python3 -I bake.py --fetch     # download the pages, the 14 clips and the diagram into data/ (git-ignored)
    python3 -I bake.py             # parse what is in data/ and write facts.json (tracked)

Nothing is typed in: the benchmark tables are the page's HTML tables, the score-against-cost
series are the rows the page ships to its own charts (in its embedded data payload), the
quoted sentences are searched for in the page's text, and the clips are measured with ffprobe.
The script fails if a number or a sentence the film relies on is not there.

Standard library only; run with ``-I`` since it reads downloaded files. ``data/`` holds
other people's material (Anthropic's pages and footage): it is never committed.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
UA = "Mozilla/5.0 (Macintosh) manim-film-research"

PAGES = {
    "release": "https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6",
    "airesearch": "https://www.anthropic.com/news/expanding-safeguards-ai-research",
    "fable": "https://www.anthropic.com/news/claude-fable-5-mythos-5",
}
ASSETS = "https://assets.claude.com/"
# name -> (file on the asset host, the label the page prints just before the video, or None)
CLIPS = {
    "circuit_55": ("ea883d166550aecc428c0d71b59caa27435a8a60.mp4", "Claude Opus 5.5"),
    "circuit_56": ("de9bb588c62cd7c208f17810da86c88aa95a7397.mp4", "Claude Opus 5.6"),
    "jigsaw_55": ("8bc8352d7245e17dc2bcc38d72424bb4b215cd8e.mp4", "Claude Opus 5.5"),
    "jigsaw_56": ("8da90e9347304ca67c474bbd4408e14457f4c501.mp4", "Claude Opus 5.6"),
    "bridge_55": ("e22eb2e716f62ef2084a6d43f7b53518ededf865.mp4", "Claude Opus 5.5"),
    "bridge_56": ("886fae760071841226c7635869d644ba76ba9bb4.mp4", "Claude Opus 5.6"),
    "redwood": ("41839f58e9e72ffb9c0ffb1ec8ef8e0c980db56b.mp4", None),
    "syrup": ("fd81d5a3f1ed6c78a02acce34937b73f81b33e5b.mp4", None),
    "slowmo": ("56f152ed1cfec9bdf8a3d724d41d9d93144bb199.mp4", None),
    "garden": ("bdd928268da115daf9270b5080ef71a453d215f6.mp4", None),
    "bakery": ("b0e57d4b3bbf2acb768e19e975f4ea9d4a3fb615.mp4", None),
    "whiteboard": ("0bc227448a6ad92d0580025db696688fb48b975a.mp4", None),
    "controls": ("813913c80bc5bd873ff2390a4cd75c5879cf0b32.mp4", None),
    "designbugs": ("638ef4ec070f74ecbbe7c53ffe365095e1c7a57e.mp4", None),
}
DIAGRAM = "d85fd08fd580021ba479d142046de99122b8f816.png"

# Sentences the narration rests on: each must be in the page's text, word for word.
QUOTES = {
    "release": {
        "same_price": "a substantial improvement on Claude Opus 5.5 and is available at the same price",
        "linux": "Opus 5.6 managed to build a working (if slow) virtual computer in three out of five attempts",
        "linux_ask": "build a virtual computer that could run a Linux desktop operating system inside a browser tab",
        "linux_10": "gave them 10 minutes to do so",
        "circuit_ask": "design a circuit board that doubled as an electric motor",
        "circuit_work": "each model had to choose the parts, design the circuit, and lay out the board",
        "circuit_56": "Opus 5.6’s board passed all of our checks in three of five attempts (missing only one check in the other two)",
        "circuit_55": "Opus 5.5’s board was missing crucial connections and never passed all the checks",
        "circuit_video": "The video is sped up; it shows the middle-scoring run of each model’s five attempts",
        "circuit_sim": "The boards are simulated and were not built in reality",
        "mythos_cyber": "on par with, or even stronger than, Claude Mythos 5.2 when it came to finding software vulnerabilities",
        "jigsaw": "Opus 5.6 finished in all five runs in 13–17 minutes; Opus 5.5 did not finish any",
        "jigsaw_how": "by using a computer to point, click, and adjust the pieces",
        "bridge": "building a scene showing the Golden Gate Bridge from dawn to night in the 3D software Blender, using only mouse and keyboard",
        "not_video_model": "It is not an image or video model",
        "by_software": "It does so by writing software",
        "redwood": "one continuous zoom from a redwood forest down to the atoms in a redwood needle",
        "syrup": "Opus 5.6 built both from scratch for a 20-second commercial of syrup pouring over pancakes",
        "syrup_ask": "Asked to build its own fluid simulator and light renderer",
        "slowmo": "a water balloon being burst, milk splashing, a match flaring, and popcorn popping",
        "bakery": "Opus 5.6 built five different design directions",
        "whiteboard": "From a Claude-generated whiteboard-style sketch, Opus 5.6 produced a working app prototype",
        "controls": "rethink 12 everyday controls in a user interface",
        "sonnet_half": "Sonnet 5.6 costs half as much per token on our API",
        "sonnet_audit": "audit 540 pages of company documents, where it found 94% of planted errors, compared with just 65% for Sonnet 5.5",
        "sonnet_edits": "Sonnet 5.6 got all 1,048 edits correct; Sonnet 5.5 missed 44 of them",
        "sonnet_bugs": "Claude fixed 10 of the 11, some as small as two pixels",
        "sonnet_free": "free users have access to Sonnet 5.6 by default",
        "block": "We’re launching Opus 5.6 with a new classifier that blocks research on pretraining large language models",
        "block_what": "work involving pretraining data, tokenizers, architectures, optimizers, and scaling",
        "block_reroute": "reroute the request to Opus 5.5 instead",
        "block_notice": "When Opus 5.5 takes over in the conversation, users will see a notice",
        "block_share": "fewer than 0.1% of sessions",
        "block_not": "general coding work, traditional machine learning research, fine-tuning",
        "block_sonnet": "Sonnet 5.6, which is less capable at AI research, does not have this classifier",
        "block_why": "AI models are getting better at finding ways to improve future AI models",
        "block_criticism": "We have received criticism for this decision since we announced it last week",
        "block_risk": "Developers could use Claude to train models that are advanced in their capabilities but that don’t have guardrails",
        "price": "Opus 5.6 costs $4 per million input tokens and $20 per million output tokens; Sonnet 5.6 costs $2 per million input tokens and $10 per million output tokens",
        "fc_caption": "At Medium effort, Opus 5.6 scores 56% to Opus 5.5’s 31% at a lower cost per rollout",
        "circuit_from": "Working from our drawings, rules, and feedback",
        "slowmo_how": "wrote simulations and used 3D software to make a simulated slow-motion video",
        "block_apps": "automatically in our apps and can be enabled by developers using our API",
        "block_trained": "trained in ways that limit what they know about pretraining research, AI architectures, and writing kernels",
        "block_false": "we continue to work on reducing false positives",
        "aa_costs": "Costs for Opus 5.6 and Sonnet 5.6 are our estimates from Artificial Analysis’s token counts",
        "highest_effort": "Unless otherwise noted, scores are at each model’s highest effort setting where reported",
        "cve_note": "CVE Rediscovery: An internal evaluation run with cyber and bio safeguards off",
    },
    "fable": {
        "tier": "Mythos-class models are a tier of Claude models that sit above our Opus class in capability",
        "fable_is": "Claude Fable 5 : a Mythos-class 1 model that we’ve made safe for general use",
    },
    "airesearch": {
        "internal": "Our internal research models do not have these limits",
        "unpopular": "We expect this approach to be unpopular",
        "all_users": "The blocks will apply to all users by default",
        "unrelated": "some legitimate research will be blocked, and sometimes some unrelated work",
    },
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def fetch():
    for sub in ("pages", "clips", "img"):
        (DATA / sub).mkdir(parents=True, exist_ok=True)
    for name, url in PAGES.items():
        out = DATA / "pages" / f"{name}.html"
        if not out.exists():
            out.write_bytes(get(url))
        print(f"page  {name:11s} {out.stat().st_size:9,d} bytes")
    for name, (file, _) in CLIPS.items():
        out = DATA / "clips" / f"{name}.mp4"
        if not out.exists():
            out.write_bytes(get(ASSETS + file))
        print(f"clip  {name:11s} {out.stat().st_size:9,d} bytes")
    out = DATA / "img" / "safeguards.png"
    if not out.exists():
        out.write_bytes(get(ASSETS + DIAGRAM))
    print(f"image safeguards  {out.stat().st_size:9,d} bytes")


# ---- reading a page ---------------------------------------------------------------------- #
def text_of(markup):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", markup, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def flight_of(src):
    """The data a Next.js page ships to its own components (the charts read theirs from it)."""
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', src)
    return "".join(json.loads('"' + c + '"') for c in chunks)


def cell(raw):
    """A table cell: its number, its unit, and what is printed under it (an effort level,
    another model's name)."""
    raw = raw.strip()
    if raw in ("–", "-", ""):
        return None
    m = re.match(r"^([\d,]+(?:\.\d+)?)(%?)\s*(.*)$", raw)
    assert m, raw
    num = m.group(1).replace(",", "")
    return {"value": float(num), "text": m.group(1) + m.group(2), "unit": m.group(2), "note": m.group(3).strip()}


def tables_of(src):
    out = []
    for m in re.finditer(r"<table\b.*?</table>", src, re.S):
        rows = []
        for r in re.finditer(r"<tr\b.*?</tr>", m.group(0), re.S):
            cells = [text_of(c.group(2)) for c in re.finditer(r"<(th|td)\b[^>]*>(.*?)</\1>", r.group(0), re.S)]
            rows.append(cells)
        head = rows[0][1:]
        body = []
        for r in rows[1:]:
            if len(r) != len(head) + 1:
                continue  # the row's label on its own (a second layout of the same row)
            # the first cell is "<category> <benchmark>": the category is the part the page sets in small type
            body.append({"label": r[0], "cells": dict(zip(head, [cell(c) for c in r[1:]], strict=True))})
        out.append({"columns": head, "rows": body})
    return out


def split_label(label, src):
    """'Agentic coding FrontierCode 2.0 Main' -> ('Agentic coding', 'FrontierCode 2.0 Main')."""
    for cat in ("Agentic scientific research", "Agentic coding", "Legal work", "General intelligence", "Business workflows",
                "Healthcare", "Visual reasoning", "Robotics", "Cybersecurity", "Computational materials science"):
        if label.startswith(cat + " "):
            return cat, label[len(cat) + 1:].replace(" †", "").replace(" ‡", "").strip()
    raise AssertionError(label)


def csv_rows(blob):
    lines = [ln for ln in blob.strip().splitlines() if ln.strip()]
    head = lines[0].split(",")
    return [dict(zip(head, ln.split(","), strict=True)) for ln in lines[1:]]


def charts_of(flight):
    """Every chart of the page: its title, its axes and its rows (the page keeps short data
    inline and long data in a text row of the payload, referenced as "$<id>")."""
    out = {}
    for m in re.finditer(r'"_type":"chart"', flight):
        seg = flight[m.start(): m.start() + 9000]
        data = re.search(r'"data":"((?:[^"\\]|\\.)*)"', seg).group(1)
        title = re.search(r'"title":"([^"]*)"', seg).group(1)
        sub = re.search(r'"subtitle":"([^"]*)"', seg)
        if data.startswith("$"):
            ref = data[1:]
            # a text row is length-delimited: the next one may follow with no newline in between
            t = re.search(r"(?<![0-9a-f])" + ref + r":T([0-9a-f]+),(?=series,x,y)", flight)
            assert t, (title, ref)
            raw = flight[t.end(): t.end() + int(t.group(1), 16)]
            # the length counts bytes: cut at the last full line
            blob = raw.encode()[: int(t.group(1), 16)].decode(errors="ignore")
        else:
            blob = json.loads('"' + data + '"')
        axes = {}
        for ax in ("xAxis", "yAxis"):
            a = re.search('"' + ax + r'":\{([^}]*)\}', seg)
            if a:
                axes[ax] = json.loads("{" + a.group(1) + "}")
        out[title] = {"subtitle": sub.group(1) if sub else "", "axes": axes, "rows": csv_rows(blob)}
    return out


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", str(path)],
                         check=True, capture_output=True, text=True).stdout  # fmt: skip
    j = json.loads(out)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"width": s["width"], "height": s["height"], "fps": int(num) / int(den), "frames": int(s["nb_frames"]),
            "duration": round(float(j["format"]["duration"]), 3)}


def bake():
    src = {name: (DATA / "pages" / f"{name}.html").read_text(encoding="utf-8", errors="replace") for name in PAGES}
    rel = src["release"]
    body = {name: text_of(s) for name, s in src.items()}
    facts = {"source": {name: {"url": url, "sha256": hashlib.sha256(src[name].encode()).hexdigest()[:16]}
                        for name, url in PAGES.items()}}
    m = re.search(r"\b(Dec \d{1,2}, 2026)\b", body["release"])
    facts["source"]["release"]["published"] = m.group(1)
    assert facts["source"]["release"]["published"] == "Dec 21, 2026"
    m = re.search(r"\b(Dec \d{1,2}, 2026)\b", body["airesearch"])
    facts["source"]["airesearch"]["published"] = m.group(1)
    m = re.search(r"Published (Jun \d{1,2}, 2026)", body["fable"])
    facts["source"]["fable"]["published"] = m.group(1)

    # ---- the three benchmark tables ---------------------------------------------------- #
    tabs = tables_of(rel)
    assert len(tabs) == 3
    assert tabs[1]["columns"] == ["Opus 5.6", "Opus 5.5", "Fable 5.2", "GPT-6.3 Astra", "Gemini 4 Neon"], tabs[1]["columns"]
    assert tabs[0]["columns"][:2] == ["Opus 5.6", "Sonnet 5.6"] and tabs[2]["columns"][:2] == ["Sonnet 5.6", "Sonnet 5.5"]
    board = []
    for k, row in enumerate(tabs[1]["rows"]):
        cat, name = split_label(row["label"], rel)
        cells = dict(row["cells"])
        for other in (tabs[0], tabs[2]):  # the same benchmark in the other two tables: more models, same numbers
            orow = other["rows"][k]
            assert split_label(orow["label"], rel) == (cat, name)
            for col, v in orow["cells"].items():
                if col in cells:
                    assert cells[col] == v, (name, col, cells[col], v)
                cells[col] = v
        board.append({"category": cat, "name": name, "cells": cells})
    assert len(board) == 11
    facts["board"] = board

    # ---- the charts ---------------------------------------------------------------------- #
    charts = charts_of(flight_of(rel))
    facts["charts"] = {}
    for title, key in (("FrontierCode 2.0", "frontiercode"), ("Artificial Analysis Intelligence Index v5.1", "aa"),
                       ("Computational materials science", "materials")):
        c = charts[title]
        series = {}
        for r in c["rows"]:
            series.setdefault(r["series"], []).append({"effort": r["label"], "cost": float(r["x"]), "score": float(r["y"])})
        facts["charts"][key] = {"title": title, "x": c["axes"]["xAxis"], "y": c["axes"]["yAxis"], "series": series}
    for title, key in (("Acting against the constitution", "against_constitution"),
                       ("Dishonesty on coding tasks", "dishonesty")):
        facts["charts"][key] = {"title": title, "subtitle": charts[title]["subtitle"],
                                "rows": [{"model": r["group"], "value": float(r["value"]), "error": float(r["error"])}
                                         for r in charts[title]["rows"]]}

    # ---- the sentences ------------------------------------------------------------------ #
    facts["quotes"] = {}
    for page, quotes in QUOTES.items():
        for key, sentence in quotes.items():
            assert sentence in body[page], (page, key, sentence)
            facts["quotes"][key] = sentence

    # ---- the clips: which is which, and what they are ------------------------------------ #
    order = [m.group(1) for m in re.finditer(r'<video\b[^>]*?src="https://assets\.claude\.com/([0-9a-f]+\.mp4)"', rel)]
    assert order == [f for f, _ in CLIPS.values()], order
    facts["clips"] = {}
    for name, (file, label) in CLIPS.items():
        at = rel.index(file)
        if label is not None:  # the model's name is the last thing printed before its video
            before = text_of(rel[at - 1500: rel.rindex("<video", 0, at)])
            assert before.endswith(label), (name, before[-60:])
        info = probe(DATA / "clips" / f"{name}.mp4")
        info["url"] = ASSETS + file
        info["sha256"] = hashlib.sha256((DATA / "clips" / f"{name}.mp4").read_bytes()).hexdigest()[:16]
        facts["clips"][name] = info
    for a, b in (("circuit_55", "circuit_56"), ("jigsaw_55", "jigsaw_56"), ("bridge_55", "bridge_56")):
        ca, cb = facts["clips"][a], facts["clips"][b]
        assert (ca["width"], ca["height"], ca["fps"]) == (cb["width"], cb["height"], cb["fps"])
        assert abs(ca["duration"] - cb["duration"]) < 0.05, (a, b)  # a pair runs side by side, in step

    # ---- the safeguards diagram: its own words (the alt text) ----------------------------- #
    alt = re.search(r'alt="(What to expect with Opus 5\.6[^"]*)"', rel)
    facts["safeguards_alt"] = html.unescape(alt.group(1))
    for area, rate in (("Cybersecurity", "under 0.5%"), ("Biology", "under 0.5%"), ("Cryptanalysis", "under 0.1%"),
                       ("LLM pretraining research", "under 0.1%")):
        seg = facts["safeguards_alt"].split(area, 1)[1]
        assert rate in seg[:400], (area, seg[:200])

    (HERE / "facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False) + "\n")
    print(f"facts.json: {len(board)} benchmarks, {len(facts['charts'])} charts, {len(facts['quotes'])} sentences, "
          f"{len(facts['clips'])} clips")
    return facts


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    bake()
