"""manimx: the shared house library of the Manim explainer series.

``from manimx import *`` gives a film everything ``from manim import *`` does,
plus the house layer:

* crisp ``Text`` (rendered at >= 60 pt, scaled down) and the house font;
  ``line_txt`` for rows and columns of text that must share a baseline;
* the palette (``BG INK MUTED FAINT PANEL GOLD GOOD BAD SKY MINT LILAC AMBER``), in
  three themes (``MX_THEME``): ``warm`` is the house look of every new film, a flat
  peach page on which the helpers below draw flat (no glow, no translucent fills) and
  ``card`` / ``soft_shadow`` lift a picture off the page;
* ``Pace`` + ``ExplainerScene`` / ``Explainer3DScene`` / ``ExplainerMixin``
  (pacing, captions, wipes, intro/outro cards, code-line focus);
* glyphs (``chip pill stamp plate arr wire make_tick make_cross dot_label``),
  ``code_panel``, data-as-picture primitives (``heatmap vcells prob_bars
  live_number``) and frame-safety helpers (``keep_inside fit_in_frame``);
* motion (``Tween Breathe Throb Travel stream ripple Do Pop``): attribute tweens,
  ambient pulses for reading holds, packets, bursts; ``Clock`` for pictures drawn
  from timed events;
* diagram pieces shared by the memory and systems films (``Ref Term Dimmer flash
  mono_line hx``): see ``manimx/diagram.py``;
* 3D with a HUD (``ExplainerStageScene HudCamera``) and mobjects that draw themselves
  (``Painter``, ``Layer``; ``PainterCamera`` for flat scenes): see ``manimx/three_d.py``.

See ``.claude/skills/manim-explainer/SKILL.md`` for how to build a film with it
and ``tools/render_lib.sh`` for rendering. Two names intentionally replace
Manim's: ``Text`` (crisp) and ``GOLD`` (the house gold).
"""

import manim as _manim
from manim import *  # noqa: F403

from .code import CODE_FS, COMMENT, FUNC, KW, NUM, PLAIN, STR, code_panel, hl_lines
from .components import (
    arr,
    card,
    chip,
    dot_label,
    make_cross,
    make_tick,
    pill,
    plate,
    soft_shadow,
    stamp,
    wire,
)
from .data import heatmap, live_number, prob_bars, vcells
from .diagram import REF_C, Dimmer, Ref, Term, curve_length, flash, hx, mono_line
from .layout import (
    CAPTION_W,
    CAPTION_Y,
    HEADER_CLEAR_Y,
    SAFE,
    fit_in_frame,
    keep_inside,
    put,
)
from .motion import (
    Breathe,
    Clock,
    Do,
    Pop,
    Shared,
    Throb,
    Travel,
    Tween,
    glow,
    glow_dot,
    mix,
    polyline,
    ripple,
    stream,
    throbs,
)
from .pacing import Pace, quick_mode
from .palette import (
    ACCENT,
    AMBER,
    BAD,
    BG,
    CODE_BAR,
    CODE_BG,
    FAINT,
    FONT,
    GOLD,
    GOOD,
    INK,
    LILAC,
    MINT,
    MONO,
    MUTED,
    PANEL,
    SKY,
)
from .scene import (
    BYLINE,
    ExplainerCameraScene,
    Explainer3DScene,
    ExplainerMixin,
    ExplainerScene,
    NarratedMixin,
    load_voice,
    rule_under,
)
from .three_d import (
    ExplainerStageScene,
    HudCamera,
    Layer,
    Painter,
    PainterCamera,
    ink,
    rgb,
)
from .text import (
    TEXT_BASE,
    BaseText,
    Text,
    _BaseText,
    _safe_t2c,
    _TEXT_BASE,
    align_baselines,
    baseline_of,
    clamp_width,
    line_txt,
    mono,
    mtext,
    own_stroke,
    safe_t2c,
    txt,
)

__all__ = [
    # text
    "Text",
    "BaseText",
    "_BaseText",
    "TEXT_BASE",
    "_TEXT_BASE",
    "txt",
    "line_txt",
    "baseline_of",
    "align_baselines",
    "mono",
    "mtext",
    "safe_t2c",
    "_safe_t2c",
    "clamp_width",
    "own_stroke",
    # palette
    "BG",
    "PANEL",
    "INK",
    "MUTED",
    "FAINT",
    "CODE_BG",
    "CODE_BAR",
    "GOLD",
    "ACCENT",
    "GOOD",
    "BAD",
    "SKY",
    "MINT",
    "LILAC",
    "AMBER",
    "FONT",
    "MONO",
    # pacing + scenes
    "Pace",
    "quick_mode",
    "ExplainerMixin",
    "NarratedMixin",
    "load_voice",
    "ExplainerScene",
    "Explainer3DScene",
    "ExplainerCameraScene",
    "rule_under",
    "BYLINE",
    # 3D scenes with a HUD, self-painting mobjects
    "ExplainerStageScene",
    "HudCamera",
    "Painter",
    "Layer",
    "PainterCamera",
    "rgb",
    "ink",
    # glyphs, code, data, layout
    "chip",
    "pill",
    "stamp",
    "plate",
    "card",
    "soft_shadow",
    "arr",
    "wire",
    "make_tick",
    "make_cross",
    "dot_label",
    "code_panel",
    "hl_lines",
    "PLAIN",
    "COMMENT",
    "KW",
    "STR",
    "FUNC",
    "NUM",
    "CODE_FS",
    "heatmap",
    "vcells",
    "prob_bars",
    "live_number",
    "SAFE",
    "HEADER_CLEAR_Y",
    "CAPTION_Y",
    "CAPTION_W",
    "keep_inside",
    "fit_in_frame",
    "put",
    # diagram pieces (references, a terminal, dimming)
    "REF_C",
    "Ref",
    "Term",
    "Dimmer",
    "flash",
    "curve_length",
    "hx",
    "mono_line",
    # motion
    "mix",
    "Clock",
    "Shared",
    "Tween",
    "Breathe",
    "Throb",
    "throbs",
    "Do",
    "Pop",
    "Travel",
    "glow",
    "glow_dot",
    "stream",
    "polyline",
    "ripple",
]
# ...plus everything `from manim import *` exports (house names above win).
__all__ += sorted({n for n in dir(_manim) if not n.startswith("_")} - set(__all__))
_HOUSE = tuple(__all__[: __all__.index("ripple") + 1])
