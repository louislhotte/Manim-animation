"""The house palette: one dark theme shared by every explainer in the series, and a
light one for films on a white page.

Neutral roles (``BG`` … ``BAD``) are identical in all films. The four hues are
the series' recurring colour *language* (the Transformer's Q/K/V, RBAC's
users/roles, …); give them a semantic alias in your film, e.g.
``Q_C = SKY`` or ``ROLE_C = LILAC``, so the meaning stays readable.

Names deliberately avoid Manim's own colour constants (``BLUE``, ``TEAL``,
``PURPLE``, ``ORANGE``) so a star-import never silently recolours a film.
``GOLD`` is the one intentional exception: the house gold replaces Manim's.

``MX_THEME=light`` (read once, at import) swaps every role for its light-page
value: white background, near-black ink, hues dark enough to read on white. The
whole library imports its colours from here, so the cards, captions, headers and
glyphs all follow. A film on white sets it before importing ``manimx``
(``os.environ.setdefault("MX_THEME", "light")``) and exports it in its render.sh
(``tools/edgecheck.py`` reads it too).
"""

import os

THEME = os.environ.get("MX_THEME", "dark").strip().lower() or "dark"

# --- neutrals -------------------------------------------------------------- #
BG = "#0E1117"  # dark slate background
PANEL = "#151A23"  # card / panel fill
INK = "#F5F3EF"  # warm white: body text
MUTED = "#8A93A6"  # secondary text, arrows, axes
FAINT = "#3A4152"  # gridlines, inactive strokes
CODE_BG = "#0A0E15"  # code-panel body
CODE_BAR = "#141C29"  # code-panel title bar

# --- status ---------------------------------------------------------------- #
GOLD = "#FFD166"  # accent, rules under titles, "the one to look at"
GOOD = "#3DD68C"  # allowed / correct / cheap
BAD = "#FF5C5C"  # denied / wrong / wasted

# --- the series hues --------------------------------------------------------- #
SKY = "#5B8DEF"  # queries, users, the byline
MINT = "#2EC4B6"  # keys, permissions, data at rest
LILAC = "#C792EA"  # tokens, roles, the hero indirection
AMBER = "#FF8C42"  # attention, danger, heat

if THEME == "light":
    BG = "#FFFFFF"  # white page
    PANEL = "#F3F5F8"
    INK = "#1C2433"  # near-black slate
    MUTED = "#5C6779"
    FAINT = "#D3D9E1"
    CODE_BG = "#F6F8FA"
    CODE_BAR = "#E8ECF1"
    GOLD = "#B27C00"  # dark enough to read as text on white
    GOOD = "#16935A"
    BAD = "#D22F3C"
    SKY = "#2563D9"
    MINT = "#0E9488"
    LILAC = "#8250C4"
    AMBER = "#E26A00"
elif THEME != "dark":
    raise ValueError(f"MX_THEME must be 'dark' or 'light', not {THEME!r}")

ACCENT = GOLD

# --- type ------------------------------------------------------------------ #
FONT = "Helvetica Neue"  # every Text; set as the default in manimx.text
MONO = "Menlo"  # code, identifiers, numbers that must line up
