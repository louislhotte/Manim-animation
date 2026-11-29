"""The film's numbers: read from ``assets/embeddings.json`` (baked by
``generate_assets.py`` from GloVe 6B 300-d and all-MiniLM-L6-v2) and checked again
here, at import, against every sentence the narration says about them.

Nothing in this file is typed in: a number that appears on screen is read from
the bake, and a claim the narrator makes is an ``assert`` below.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

_RAW = json.loads((Path(__file__).resolve().parent / "assets" / "embeddings.json").read_text(encoding="utf-8"))

# ---- GloVe ------------------------------------------------------------------- #
GLOVE = _RAW["glove"]
assert GLOVE["dim"] == 300 and GLOVE["vocab"] == 400_000 and GLOVE["tokens"] == 6_000_000_000

# ---- scene 1: the map of words ------------------------------------------------- #
_MAP = _RAW["map"]
WORDS = _MAP["words"]
FAMILY = _MAP["family"]
FAMILIES = _MAP["families"]
XYZ = np.array(_MAP["xyz"], dtype=float)
WORD_ID = {w: i for i, w in enumerate(WORDS)}
KING = np.array(_MAP["king"], dtype=float)  # the 300 numbers of "king"
KING_NEAR = _MAP["king_near"]  # [[word, cosine], ...] its five nearest words, of 400,000
SAME_FAMILY = _MAP["same_family_share"]  # nearest neighbour from the same family
assert len(KING) == 300 and len(WORDS) == len(XYZ) == len(set(WORDS))
assert [w for w, _ in KING_NEAR] == ["queen", "prince", "monarch", "kingdom", "throne"]
assert SAME_FAMILY > 0.8  # not said in the film; the README quotes it


def family_ids(name):
    """Indices of the words of one family."""
    return np.array([i for i, f in enumerate(FAMILY) if f == name])


# ---- scene 2: directions -------------------------------------------------------- #
GENDER = _RAW["gender"]
G_POINTS = {w: np.array(p, dtype=float) for w, p in GENDER["points"].items()}
G_PAIRS = [tuple(p) for p in GENDER["view_pairs"] + GENDER["more_pairs"]]
G_LANDING = np.array(GENDER["landing"], dtype=float)  # king - man + woman, in the view
G_NEAREST = GENDER["nearest"]  # nearest words to it, king / man / woman set aside
assert len(G_PAIRS) == 8
# "point the same way": every step within 10 degrees of man -> woman in the view
assert all(abs(a) < 10 for a in GENDER["angles_in_view"].values()), GENDER["angles_in_view"]
# "the nearest word, apart from the three you used, is queen"; with them, king comes first
assert G_NEAREST[0][0] == "queen"
assert [w for w, _ in GENDER["nearest_with_inputs"][:2]] == ["king", "queen"]
# the landing spot is drawn nearer to queen than to any other word of the view
_d = {w: float(np.linalg.norm(p - G_LANDING)) for w, p in G_POINTS.items()}
assert min(_d, key=_d.get) == "queen", _d

CAPITALS = _RAW["capitals"]
C_POINTS = {w: np.array(p, dtype=float) for w, p in CAPITALS["points"].items()}
C_STEP = np.array(CAPITALS["step"], dtype=float)  # france -> paris, in the view
C_TRIALS = CAPITALS["trials"]  # that step, started from every other country of the map
C_HITS = sum(t["hit"] for t in C_TRIALS)
C_MISSES = {t["country"]: t["found"] for t in C_TRIALS if not t["hit"]}
# "tried on forty-three other countries, it lands on the capital thirty-five times"
assert (C_HITS, len(C_TRIALS)) == (35, 43) == (CAPITALS["hits"], len(C_TRIALS))
# "most of its misses are the country's biggest city: Sydney, Toronto, Istanbul"
BIGGEST = CAPITALS["biggest_city"]
assert all(C_MISSES[c] == city for c, city in BIGGEST.items()) and len(BIGGEST) > len(C_MISSES) / 2
assert {BIGGEST[c] for c in ("australia", "canada", "turkey")} == {"sydney", "toronto", "istanbul"}

# ---- scenes 3 and 4: the handbook ------------------------------------------------- #
PAGES = _RAW["pages"]
TITLES = PAGES["titles"]
P_XYZ = np.array(PAGES["xyz"], dtype=float)
Q_XYZ = np.array(PAGES["question_xyz"], dtype=float)
QUESTION = PAGES["question"]
Q_VEC = np.array(PAGES["question_vec"], dtype=float)
SIM = np.array(PAGES["sim"], dtype=float)  # cosine similarity of every page to the question
ORDER = PAGES["order"]  # pages, closest first
SHARED = PAGES["shared"]  # words each title has in common with the question
DECOY = PAGES["decoy"]  # the page a keyword search would rank first
LIKED = PAGES["liked"]
SIM_LIKED = np.array(PAGES["sim_liked"], dtype=float)
NEAR_LIKED = PAGES["near_liked"]
SAMPLES = {t: np.array(v, dtype=float) for t, v in PAGES["sample_vecs"].items()}  # three pages, 384 numbers each
assert len(TITLES) == 120 and PAGES["dim"] == 384 == len(Q_VEC)
BEST = ORDER[0]
# "the winner shares no word with the question; the page that shares three comes second"
assert SHARED[BEST] == [] and ORDER[1] == DECOY and len(SHARED[DECOY]) == 3
assert max(len(s) for s in SHARED) == 3 and sum(len(s) == 3 for s in SHARED) == 1
assert SIM[BEST] > SIM[DECOY] + 0.15
