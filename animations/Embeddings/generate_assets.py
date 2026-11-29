# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scikit-learn>=1.5", "fastembed>=0.7"]
# ///
"""Bake every number the film shows into ``assets/embeddings.json``.

    uv run generate_assets.py          # creates its own environment (see the header)

Two real models, nothing invented:

* **GloVe 6B, 300 dimensions** (Pennington, Socher, Manning, 2014): 400,000 lower-case
  words, trained on 6 billion tokens of Wikipedia 2014 and Gigaword 5. Downloaded
  once (862 MB) into ``~/.cache/manimx/glove``. Scenes 1 and 2.
* **all-MiniLM-L6-v2** (sentence-transformers, 384 dimensions), run locally with
  fastembed / ONNX. Scenes 3 and 4.

What is computed, and asserted here because the film says it:

* the 300 numbers of "king" and its five nearest words;
* a 3-D map of ``wordlist.py`` (t-SNE on cosine distance: it keeps neighbours
  together, it does not keep directions);
* scene 2's flat view: the plane spanned by the two steps of man / woman / king /
  queen, with six more pairs that had no say in choosing it; where
  ``king - man + woman`` lands, and the words nearest to that spot;
* the step from france to paris, started from every other country of the map
  whose capital is one word (43 of them), and what it finds;
* the handbook of ``corpus.py`` and one question, embedded; the similarity of
  every page to the question and to one page; a 3-D map of the pages.

The film never recomputes anything: ``data.py`` reads the JSON and re-asserts the
facts the narration states.
"""

from __future__ import annotations

import io
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from corpus import KEYWORD_PAGE, LIKED_PAGE, QUESTION, SAMPLE_PAGES, pages  # noqa: E402
from wordlist import CAPITAL_OF, FAMILIES, MORE_PAIRS, VIEW_PAIRS, all_words  # noqa: E402

CACHE = Path.home() / ".cache" / "manimx" / "glove"
GLOVE_URLS = [
    "https://downloads.cs.stanford.edu/nlp/data/glove.6B.zip",
    "https://huggingface.co/stanfordnlp/glove/resolve/main/glove.6B.zip",
]
GLOVE_TXT = "glove.6B.300d.txt"
SENTENCE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SEED = 7


# --------------------------------------------------------------------------- #
# GloVe
# --------------------------------------------------------------------------- #
def load_glove():
    """(words, matrix). The text file is read out of the zip once and cached."""
    npy, vocab = CACHE / "glove.6B.300d.npy", CACHE / "glove.6B.300d.vocab.txt"
    if not (npy.exists() and vocab.exists()):
        archive = CACHE / "glove.6B.zip"
        if not archive.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            for url in GLOVE_URLS:
                try:
                    print(f">> downloading {url} (862 MB)")
                    req = urllib.request.Request(url, headers={"User-Agent": "manimx-bake"})
                    part = archive.with_suffix(".part")
                    with urllib.request.urlopen(req) as r, part.open("wb") as f:
                        while chunk := r.read(1 << 22):
                            f.write(chunk)
                    part.rename(archive)
                    break
                except OSError as e:
                    print(f"   failed: {e}")
            else:
                raise SystemExit("could not download glove.6B.zip")
        words, rows = [], []
        with zipfile.ZipFile(archive).open(GLOVE_TXT) as f:
            for line in io.TextIOWrapper(f, encoding="utf-8", newline="\n"):
                w, rest = line.rstrip("\n").split(" ", 1)
                words.append(w)
                rows.append(np.array(rest.split(" "), dtype=np.float32))
        np.save(npy, np.vstack(rows))
        vocab.write_text("\n".join(words), encoding="utf-8")
    words = vocab.read_text(encoding="utf-8").split("\n")
    X = np.load(npy)
    if words[-1] == "<unk>":  # this mirror appends the vector of unknown words
        words, X = words[:-1], X[:-1]
    assert X.shape == (400_000, 300) and len(set(words)) == 400_000, X.shape
    return words, X


class Glove:
    def __init__(self):
        self.words, self.X = load_glove()
        self.idx = {w: i for i, w in enumerate(self.words)}
        self.N = self.X / np.linalg.norm(self.X, axis=1, keepdims=True).clip(1e-9)

    def v(self, w):
        return self.X[self.idx[w]].astype(np.float64)

    def nearest(self, vec, k, exclude=()):
        """The ``k`` words whose vectors make the smallest angle with ``vec``."""
        s = self.N @ (vec / np.linalg.norm(vec)).astype(np.float32)
        out = []
        for i in np.argsort(-s)[: k + len(exclude) + 2]:
            if self.words[i] not in exclude:
                out.append([self.words[i], round(float(s[i]), 4)])
            if len(out) == k:
                break
        return out


def cos(a, b):
    return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


def unit(a):
    return a / np.linalg.norm(a)


def tsne3(N, perplexity, seed=SEED):
    """A 3-D map that keeps neighbours together (cosine distance), centred, unit spread."""
    from sklearn.manifold import TSNE

    Y = TSNE(
        n_components=3, metric="cosine", perplexity=perplexity, init="pca",
        random_state=seed, max_iter=2500,
    ).fit_transform(N)  # fmt: skip
    Y = Y - Y.mean(0)
    return Y / np.sqrt((Y**2).sum(1).mean())


def keeps_neighbours(N, Y, k_hi=5, k_lo=10):
    """Share of each point's ``k_hi`` nearest (cosine, full space) found among its
    ``k_lo`` nearest on the map."""
    S = N @ N.T
    np.fill_diagonal(S, -1)
    hi = np.argsort(-S, 1)[:, :k_hi]
    D = ((Y[:, None] - Y[None]) ** 2).sum(-1)
    np.fill_diagonal(D, np.inf)
    lo = np.argsort(D, 1)[:, :k_lo]
    return float(np.mean([len(set(a) & set(b)) / k_hi for a, b in zip(hi, lo, strict=True)]))


# --------------------------------------------------------------------------- #
# scenes 1 and 2: words
# --------------------------------------------------------------------------- #
def bake_words(g: Glove):
    listed = all_words()
    missing = [w for w, _ in listed if w not in g.idx]
    assert not missing, f"not in GloVe: {missing}"
    words = [w for w, _ in listed]
    family = [f for _, f in listed]
    M = np.array([g.v(w) for w in words])
    N = M / np.linalg.norm(M, axis=1, keepdims=True)
    Y = tsne3(N, perplexity=22)

    # is a word's nearest neighbour (among the map's words) from its own family?
    S = N @ N.T
    np.fill_diagonal(S, -1)
    same = float(np.mean([family[i] == family[j] for i, j in enumerate(S.argmax(1))]))
    assert same > 0.8, same

    king_near = g.nearest(g.v("king"), 5, exclude={"king"})
    assert [w for w, _ in king_near] == ["queen", "prince", "monarch", "kingdom", "throne"], king_near
    assert all(w in words for w, _ in king_near)

    out = {
        "words": words,
        "family": family,
        "xyz": np.round(Y, 4).tolist(),
        "families": list(FAMILIES),
        "same_family_share": round(same, 4),
        "map_keeps": round(keeps_neighbours(N, Y), 4),
        "king": [float(f"{x:.5g}") for x in g.X[g.idx["king"]]],  # as printed in the GloVe file
        "king_near": king_near,
    }
    print(f"words: {len(words)} in {len(FAMILIES)} families; nearest neighbour in the same family "
          f"{same:.1%}; map keeps {out['map_keeps']:.1%} of 5 nearest among 10")  # fmt: skip
    return out


def bake_gender(g: Glove):
    man, woman, king, queen = (g.v(w) for w in ("man", "woman", "king", "queen"))
    # the view: the plane of the two steps, averaged over the two pairs that show each
    x = unit((woman - man) + (queen - king))
    y = (king - man) + (queen - woman)
    y = unit(y - (y @ x) * x)
    origin = (man + woman + king + queen) / 4

    def place(vec):
        d = vec - origin
        return [round(float(d @ x), 4), round(float(d @ y), 4)]

    pairs = VIEW_PAIRS + MORE_PAIRS
    points = {w: place(g.v(w)) for p in pairs for w in p}
    # every step points the same way in this view (within 25 degrees of man -> woman)
    ref = np.subtract(points["woman"], points["man"])
    angles = {}
    for a, b in pairs:
        d = np.subtract(points[b], points[a])
        ang = float(np.degrees(np.arctan2(d[1], d[0]) - np.arctan2(ref[1], ref[0])))
        angles[f"{a}>{b}"] = round(ang, 1)
        assert abs(ang) < 25 and d[0] > 0, (a, b, ang)
    # ... and in the full space, each of them leans the same way as man -> woman
    full = {f"{a}>{b}": round(cos(g.v(b) - g.v(a), woman - man), 3) for a, b in pairs}
    assert all(c > 0.35 for c in full.values()), full

    target = king - man + woman
    with_inputs = g.nearest(target, 3)
    without = g.nearest(target, 4, exclude={"king", "man", "woman"})
    assert with_inputs[0][0] == "king" and with_inputs[1][0] == "queen", with_inputs
    assert without[0][0] == "queen", without
    out = {
        "points": points,
        "view_pairs": VIEW_PAIRS,
        "more_pairs": MORE_PAIRS,
        "landing": place(target),
        "nearest": without,  # the three words of the sum set aside (the usual convention)
        "nearest_with_inputs": with_inputs,
        "angles_in_view": angles,
        "cos_with_man_woman": full,
        "share_in_view": {
            w: round(float(np.linalg.norm(np.array(points[w])) / np.linalg.norm(g.v(w) - origin)), 3)
            for w in ("man", "woman", "king", "queen")
        },
    }
    print("gender view:", {k: v for k, v in points.items() if k in ("man", "woman", "king", "queen")})
    print("   landing", out["landing"], "nearest", without, "| with inputs", with_inputs)
    print("   angles in view", angles)
    return out


def bake_capitals(g: Glove):
    """The step from france to paris, started from every other country of the map."""
    countries = [c for c in CAPITAL_OF if c != "france"]
    step = g.v("paris") - g.v("france")
    trials = []
    for country in countries:
        target = g.v(country) + step
        near = g.nearest(target, 3, exclude={"france", "paris", country})
        trials.append({"country": country, "capital": CAPITAL_OF[country], "found": near[0][0],
                       "nearest": near, "hit": near[0][0] == CAPITAL_OF[country]})  # fmt: skip
    hits = sum(t["hit"] for t in trials)
    misses = {t["country"]: t["found"] for t in trials if not t["hit"]}
    # what the narration says: 35 of 43; most misses are the country's biggest city
    assert (hits, len(trials)) == (35, 43), (hits, len(trials), misses)
    biggest = {"scotland": "glasgow", "switzerland": "zurich", "turkey": "istanbul",
               "australia": "sydney", "canada": "toronto"}  # fmt: skip
    assert all(misses.get(c) == city for c, city in biggest.items()), misses
    assert len(biggest) > len(misses) / 2

    # the view: x = the average step (capital - country), y = the widest spread left
    # once that step is taken out (it turns out to follow the map of the world)
    shown = sorted({w for c, cap in CAPITAL_OF.items() for w in (c, cap)} | set(biggest.values()))
    M = np.array([g.v(w) for w in shown])
    mu = M.mean(0)
    x = unit(np.mean([g.v(cap) - g.v(c) for c, cap in CAPITAL_OF.items()], axis=0))
    R = (M - mu) - np.outer((M - mu) @ x, x)
    y = np.linalg.svd(R, full_matrices=False)[2][0]
    if (g.v("japan") - mu) @ y < 0:  # deterministic: japan in the upper half
        y = -y

    def place(vec):
        d = vec - mu
        return [round(float(d @ x), 4), round(float(d @ y), 4)]

    points = {w: place(g.v(w)) for w in shown}
    for t in trials:
        t["landing"] = place(g.v(t["country"]) + step)
    ref = np.subtract(points["paris"], points["france"])
    assert ref[0] > 0 and abs(np.degrees(np.arctan2(ref[1], ref[0]))) < 20, ref
    print(f"capitals: {hits}/{len(trials)} found by the france -> paris step; misses {misses}")
    return {"points": points, "trials": trials, "hits": hits, "biggest_city": biggest,
            "step": [round(float(ref[0]), 4), round(float(ref[1]), 4)]}  # fmt: skip


# --------------------------------------------------------------------------- #
# scenes 3 and 4: pages
# --------------------------------------------------------------------------- #
def tokens(s):
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def bake_pages():
    from fastembed import TextEmbedding

    model = TextEmbedding(SENTENCE_MODEL)
    listed = pages()
    titles = [t for t, _ in listed]
    assert len(titles) == len(set(titles)) == 120
    E = np.array(list(model.embed(titles)), dtype=np.float64)
    q = np.array(list(model.embed([QUESTION])), dtype=np.float64)[0]
    assert E.shape == (120, 384)
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    q /= np.linalg.norm(q)

    sim = E @ q
    order = [int(i) for i in np.argsort(-sim)]
    best, second = order[0], order[1]
    decoy = titles.index(KEYWORD_PAGE)
    shared = [sorted(tokens(QUESTION) & tokens(t)) for t in titles]
    # what the narration says: the best page shares no word with the question; the
    # page a keyword search would rank first (most shared words) comes second
    assert titles[best] == "Pets and animals on company premises" and shared[best] == []
    assert max(range(120), key=lambda i: len(shared[i])) == decoy and len(shared[decoy]) == 3
    assert second == decoy, titles[second]
    assert sim[best] - sim[second] > 0.15

    liked = titles.index(LIKED_PAGE)
    sim_liked = E @ E[liked]
    near_liked = [int(i) for i in np.argsort(-sim_liked) if i != liked][:4]

    # the map: the pages and the question together, so the question has a place on it
    Y = tsne3(np.vstack([E, q]), perplexity=12)
    out = {
        "model": SENTENCE_MODEL,
        "dim": int(E.shape[1]),
        "question": QUESTION,
        "question_vec": [round(float(v), 5) for v in q],
        "sample_vecs": {t: [round(float(v), 5) for v in E[titles.index(t)]] for t in SAMPLE_PAGES},
        "titles": titles,
        "topic": [k for _, k in listed],
        "xyz": np.round(Y[:-1], 4).tolist(),
        "question_xyz": np.round(Y[-1], 4).tolist(),
        "sim": [round(float(s), 4) for s in sim],
        "order": order,
        "shared": shared,
        "decoy": decoy,
        "liked": liked,
        "sim_liked": [round(float(s), 4) for s in sim_liked],
        "near_liked": near_liked,
        "map_keeps": round(keeps_neighbours(np.vstack([E, q]), Y), 4),
    }
    print("question:", QUESTION)
    for r in order[:4]:
        print(f"   {sim[r]:.3f}  {titles[r]}  shared={shared[r]}")
    print("related to", repr(LIKED_PAGE), [(titles[i], round(float(sim_liked[i]), 3)) for i in near_liked])
    return out


def main():
    g = Glove()
    out = {
        "glove": {"name": "GloVe 6B", "dim": 300, "vocab": len(g.words), "tokens": 6_000_000_000},
        "map": bake_words(g),
        "gender": bake_gender(g),
        "capitals": bake_capitals(g),
        "pages": bake_pages(),
    }
    path = HERE / "assets" / "embeddings.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"wrote {path} ({path.stat().st_size / 1024:.0f} kB)")


if __name__ == "__main__":
    try:
        import fastembed  # noqa: F401
        import sklearn  # noqa: F401
    except ImportError:
        raise SystemExit(
            "generate_assets.py needs scikit-learn and fastembed, which the render venv does "
            "not have.\nRun it with uv, which reads the dependencies from the file's header:\n"
            "    uv run generate_assets.py"
        ) from None
    main()
