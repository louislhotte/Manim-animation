"""Static checks for the explainer house rules (no rendering needed).

    python3 tools/lint_film.py animations/KVCache/kv_cache.py
    python3 tools/lint_film.py animations/*/[a-z]*.py --summary

Errors (exit 1) break a hard rule; warnings are smells worth a look:

  E101  Tex / MathTex / DecimalNumber / Integer: needs LaTeX (the repo is LaTeX-free)
  E102  em-dash in rendered text (reads as an "AI tell"; use . : or ,)
  E103  arr()/Arrow() endpoint is a bare name: pass box.get_right(), not box
  E104  subtitles: narration/config.json asks for them, or a .srt sits beside a video
  W201  font size < 16: unreadable on a phone at 1080p
  W202  rendered string > 100 chars: Pango soft-wraps it; split the sentence
  W203  slide-deck smell: "in one card/breath", bullet glyphs, tick-lists
  W204  no on-screen cite() although the docstring names a paper / dataset
        (captioned films only, the ones made before the house look)
  W205  CurvedArrow: verify the bow direction in a rendered frame
  W206  scene method has no visual besides text (a slide, not a picture)
  W207  a sentence on screen (caption, source line, card subtitle): the house look is
        a title and a picture; the voice carries the line, the README the sources
  W208  white or yellow on a light page (WHITE, YELLOW, or an Indicate / Flash /
        Circumscribe / SurroundingRectangle left at its yellow default): it washes out

E104, W207 and W208 apply to films in the house look, that is on the warm page
(``MX_THEME=warm`` in the film's render.sh, module or kit.py); W204 to films on
another page that print captions. See .claude/skills/manim-explainer/reference/look.md.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
from collections import Counter
from pathlib import Path

TEXT_FUNCS = {
    "Text",
    "BaseText",
    "MarkupText",
    "Paragraph",
    "txt",
    "mono",
    "say",
    "caption",
    "swap_cap",
    "takeaway",
    "cite",
    "chip",
    "pill",
    "stamp",
    "bottomcap",
    "section_header",
    "show_say",
    "replace_say",
    "set_cap",
    "tok_box",
    "dot_label",
}
LATEX = {
    "Tex",
    "MathTex",
    "SingleStringMathTex",
    "DecimalNumber",
    "Integer",
    "Variable",
}
TEXT_ONLY_OK = {"play_intro", "play_outro", "introduction", "play_all"}
MOBJECT_CTORS = {
    "VGroup",
    "Group",
    "Rectangle",
    "RoundedRectangle",
    "Square",
    "Circle",
    "Dot",
    "Text",
    "BaseText",
    "txt",
    "mono",
    "chip",
    "pill",
    "stamp",
    "plate",
    "tok_box",
    "Polygon",
    "SurroundingRectangle",
    "ImageMobject",
    "Ellipse",
    "Star",
    "RegularPolygon",
    "Triangle",
    "image_card",
    "node_box",
    "person",
    "padlock",
    "browser",
}
# calls that only place text or run plumbing: a scene made of nothing else is a slide
TEXTY = TEXT_FUNCS | {
    "play",
    "wait",
    "beat",
    "read",
    "settle",
    "wipe",
    "card_wait",
    "clear_cap",
    "add",
    "remove",
    "FadeIn",
    "FadeOut",
    "Write",
    "Transform",
    "ReplacementTransform",
    "TransformMatchingStrings",
    "AddTextLetterByLetter",
    "Indicate",
    "Circumscribe",
    "LaggedStart",
    "AnimationGroup",
    "Succession",
    "VGroup",
    "Group",
    "arrange",
    "next_to",
    "move_to",
    "to_edge",
    "to_corner",
    "shift",
    "scale",
    "set_color",
    "align_to",
    "set_opacity",
    "scale_to_fit_width",
    "animate",
    "get_center",
    "get_top",
    "get_bottom",
    "get_left",
    "get_right",
    "clamp_width",
    "range",
    "len",
    "zip",
    "enumerate",
    "min",
    "max",
    "set",
    "copy",
    "Line",
    "Underline",
    "make_tick",
    "make_cross",
    "dot_label",
    "set_width",
    "set_stroke",
    "set_fill",
}
PAPER = re.compile(r"arXiv|et al\.|NeurIPS|ICLR|ICML|CVPR|ACL|dataset|benchmark", re.I)
# the house look (a title and a picture on the warm page): what puts a sentence on screen
SENTENCE_FUNCS = {
    "caption",
    "say",
    "tell",
    "cap",
    "lead",
    "keep",
    "note",
    "cite",
    "takeaway",
    "swap_cap",
}
CARD_TEXT = {"SUBTITLE", "TAGLINE", "RECAP"}  # the cards carry the title and the byline
YELLOW_BY_DEFAULT = {"Indicate", "Flash", "Circumscribe", "SurroundingRectangle"}
THEME_RE = re.compile(r"MX_THEME[\"']?\s*[=,]\s*[\"']?([A-Za-z]+)")
_FOLDERS_SEEN: set = set()


def theme_of(path: Path) -> str:
    """The page a film is drawn on: ``MX_THEME`` as its folder sets it (the export in
    render.sh, or a ``setdefault`` in the module or its kit.py); dark when it does not."""
    for f in (path.parent / "render.sh", path, path.parent / "kit.py"):
        if f.exists():
            m = THEME_RE.search(f.read_text())
            if m:
                return m.group(1).lower()
    return "dark"


def subtitle_traces(folder: Path):
    """What would put subtitles on a film of this folder: the flag that makes place.py
    write a .srt, or a .srt beside a video of the same name (players load it by itself)."""
    cfg = folder / "narration" / "config.json"
    if cfg.exists():
        try:
            asked = json.loads(cfg.read_text()).get("subtitles")
        except ValueError:
            asked = False
        if asked:
            yield cfg, '"subtitles": true: a film never carries subtitles'
    for srt in sorted(folder.glob("*.srt")) + sorted(folder.glob("media/*.srt")):
        if any(srt.with_suffix(ext).exists() for ext in (".mp4", ".mov", ".mkv")):
            yield srt, "a .srt beside its video is loaded as subtitles: delete it"


def call_name(node: ast.Call) -> str:
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return ""


def strings_in(node):
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            yield n
        elif isinstance(n, ast.JoinedStr):
            yield n


def lint(path: Path):
    src = path.read_text()
    tree = ast.parse(src)
    out = []

    def add(node, code, msg):
        out.append((path, getattr(node, "lineno", 0), code, msg))

    doc = ast.get_docstring(tree) or ""
    has_cite = "cite(" in src
    house_look = theme_of(path) == "warm"
    if house_look:
        if path.parent not in _FOLDERS_SEEN:  # once per film, not once per module
            _FOLDERS_SEEN.add(path.parent)
            for where, why in subtitle_traces(path.parent):
                out.append((where, 0, "E104", why))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id in ("WHITE", "YELLOW"):
                add(
                    node,
                    "W208",
                    f"{node.id} washes out on a light page: darken the hue "
                    "(mix(c, INK, t)) or use PANEL, the cream of the cards",
                )
            # SUBTITLE = "..."  or  TITLE, SUBTITLE = "...", "..."
            if isinstance(node, ast.Assign):
                pairs = []
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        pairs.append((t, node.value))
                    elif isinstance(t, ast.Tuple) and isinstance(node.value, ast.Tuple):
                        pairs += list(zip(t.elts, node.value.elts, strict=False))
                for t, v in pairs:
                    if (
                        isinstance(t, ast.Name)
                        and t.id in CARD_TEXT
                        and not (isinstance(v, ast.Constant) and not v.value)
                    ):
                        add(
                            t,
                            "W207",
                            f"{t.id} puts a sentence on a card: the cards carry "
                            "the title and the byline only",
                        )
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = call_name(node)
        if (
            house_look
            and name in SENTENCE_FUNCS
            and isinstance(node.func, ast.Attribute)
        ):
            add(
                node,
                "W207",
                f"{name}() puts a sentence on screen: start the beat with voice(), "
                "keep sources in the README",
            )
        if (
            house_look
            and name in YELLOW_BY_DEFAULT
            and isinstance(node.func, ast.Name)
            and not any(
                kw.arg in ("color", "stroke_color", None) for kw in node.keywords
            )
        ):
            add(
                node,
                "W208",
                f"{name}() without color= is yellow, which washes out on a light "
                "page: pass a hue, or the hue darkened with INK",
            )
        if name in LATEX and isinstance(node.func, ast.Name):
            add(node, "E101", f"{name}() needs LaTeX; build it from Text / mtext()")
        if name in TEXT_FUNCS:
            for s in strings_in(node):
                val = s.value if isinstance(s, ast.Constant) else ast.unparse(s)
                if "—" in val:
                    add(s, "E102", f"em-dash in rendered text: {val[:50]!r}")
                if isinstance(s, ast.Constant) and len(val) > 100 and "\n" not in val:
                    add(s, "W202", f"{len(val)}-char line will soft-wrap: split it")
                if re.search(r"in one (card|breath)|^\s*[•●▪]", val):
                    add(s, "W203", f"slide-deck phrasing/bullets: {val[:50]!r}")
            for kw in node.keywords:
                if (
                    kw.arg in ("font_size", "fs")
                    and isinstance(kw.value, ast.Constant)
                    and isinstance(kw.value.value, int | float)
                    and kw.value.value < 16
                ):
                    add(
                        kw.value,
                        "W201",
                        f"{kw.arg}={kw.value.value} is too small to read",
                    )
        if name == "CurvedArrow":
            add(
                node, "W205", "CurvedArrow: check the bow direction in a rendered frame"
            )

    # E103: arrow endpoints that are names bound to a mobject in the same function
    for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
        mobs = set()
        for st in ast.walk(fn):
            if (
                isinstance(st, ast.Assign)
                and isinstance(st.value, ast.Call)
                and call_name(st.value) in MOBJECT_CTORS
            ):
                mobs |= {t.id for t in st.targets if isinstance(t, ast.Name)}
        for c in ast.walk(fn):
            if isinstance(c, ast.Call) and call_name(c) in (
                "arr",
                "Arrow",
                "harrow",
                "DoubleArrow",
            ):
                for a in c.args[:2]:
                    if isinstance(a, ast.Name) and a.id in mobs:
                        add(
                            a,
                            "E103",
                            f"{call_name(c)}({a.id}, ...): {a.id} is a mobject; "
                            f"pass an edge point such as {a.id}.get_right()",
                        )

    # only a film that prints sentences owes the viewer its source on screen: one that
    # is all voice and picture (the house look, on any page) keeps it in the README
    captioned = any(
        isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and call_name(n) in SENTENCE_FUNCS - {"cite", "note"}
        for n in ast.walk(tree)
    )
    if PAPER.search(doc) and not has_cite and captioned and not house_look:
        add(
            tree,
            "W204",
            "docstring cites a paper/dataset but nothing calls cite() on screen",
        )

    # text-only scene methods (slides)
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        for fn in [m for m in cls.body if isinstance(m, ast.FunctionDef)]:
            if not fn.name.startswith("scene_") or fn.name in TEXT_ONLY_OK:
                continue
            calls = {call_name(c) for c in ast.walk(fn) if isinstance(c, ast.Call)} - {
                ""
            }
            if calls and calls <= TEXTY:
                add(
                    fn,
                    "W206",
                    f"{fn.name}() draws no visual besides text: make the picture carry it",
                )
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--summary", action="store_true", help="per-file counts only")
    ap.add_argument("--errors-only", action="store_true")
    args = ap.parse_args()
    errors = 0
    for f in args.files:
        if f.name.startswith(("generate", "fetch", "bake", "verify", "_")):
            continue
        try:
            found = lint(f)
        except SyntaxError as e:
            print(f"{f}:{e.lineno}: E000 syntax error: {e.msg}")
            errors += 1
            continue
        if args.errors_only:
            found = [x for x in found if x[2].startswith("E")]
        errors += sum(1 for x in found if x[2].startswith("E"))
        if args.summary:
            c = Counter(code for *_, code, _ in found)
            if c:
                print(f"{f}: " + " ".join(f"{k}x{v}" for k, v in sorted(c.items())))
        else:
            for p, line, code, msg in found:
                print(f"{p}:{line}: {code} {msg}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
