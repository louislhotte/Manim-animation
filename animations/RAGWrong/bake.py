"""bake.py: the measurements behind the film, from QASPER (dev split, v0.3).

QASPER (Dasigi et al., NAACL 2021, CC BY 4.0) is 1,585 NLP papers with questions written by
people who had read only the title and abstract, answered by other people who read the whole
paper and marked the paragraphs that hold the answer (the evidence). That marking is what makes
recall measurable: a retriever's recall on a question is the share of its evidence paragraphs
that the retriever put in the prompt.

Every number the film shows or says comes from here (written to ``facts.json``):

  * the paper is cut into its paragraphs, each with its heading path (``Experiments ::: Data``)
  * questions: answerable, with at least one annotator whose evidence is all text paragraphs
    found in the paper (figure and table evidence is left out: QASPER has their captions only)
  * recall on a question = max over its annotators of |evidence in the prompt| / |evidence|
    (QASPER's own evaluation also takes the best annotator)
  * tokens = what the prompt holds besides the question, counted with the o200k tokenizer
  * retrievers: BM25, and BAAI/bge-small-en-v1.5 embeddings (``embed.py``, run here with MLX)

    ~/docs/mlx-audio/.venv/bin/python -I bake.py            # needs data/ (see README)
    ~/docs/mlx-audio/.venv/bin/python -I bake.py --report   # print the tables, write nothing
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # embed.py (run with -I: nothing else of the folder is imported)
DATA = HERE / "data"
QASPER = DATA / "qasper" / "qasper-dev-v0.3.json"
O200K = DATA / "models" / "o200k" / "tokenizer.json"
KS = tuple(range(1, 61))  # every k: the curves of the fourth view are drawn point by point

STOP = set("""a an the of in on for to and or is are was were be been being by with as at from that this these those it
its they them their we our you your he she his her do does did done which what who whom whose when where why how than
then there here into onto over under about after before between both each few more most other some such no nor not only
own same so too very can will just should would could may might must shall also any all""".split())


def words(s):
    """BM25's terms: lower case, no stop words, a light suffix strip."""
    out = []
    for t in re.findall(r"[a-z0-9]+", s.lower()):
        if t in STOP:
            continue
        for suf in ("ing", "ed", "es", "s"):
            if len(t) > len(suf) + 3 and t.endswith(suf):
                t = t[: -len(suf)]
                break
        out.append(t)
    return out


def load():
    """Papers as lists of paragraphs (heading path, text) and the questions with their evidence."""
    raw = json.loads(QASPER.read_text())
    papers, questions, dropped = {}, [], collections.Counter()
    for pid, p in raw.items():
        units = [(["Abstract"], p["abstract"].strip())]
        for s in p["full_text"]:
            path = [h.strip() for h in (s["section_name"] or "").split(":::") if h.strip()] or ["(untitled)"]
            units += [(path, t.strip()) for t in s["paragraphs"] if t.strip()]
        papers[pid] = {"title": p["title"], "units": units}
        index = {t: i for i, (_, t) in enumerate(units) if i > 0}
        for q in p["qas"]:
            golds = []
            for a in q["answers"]:
                a = a["answer"]
                if a["unanswerable"] or not a["evidence"]:
                    dropped["unanswerable or no evidence"] += 1
                    continue
                ev = [e.strip() for e in a["evidence"]]
                if any(e.startswith("FLOAT SELECTED") for e in ev):
                    dropped["figure or table evidence"] += 1
                    continue
                idx = [index.get(e) for e in ev]
                if any(i is None for i in idx):
                    dropped["evidence not found as a paragraph"] += 1
                    continue
                golds.append(sorted(set(idx)))
            if golds:
                questions.append({"paper": pid, "id": q["question_id"], "q": q["question"], "golds": golds})
    return raw, papers, questions, dropped


class BM25:
    def __init__(self, docs, k1=1.2, b=0.75):
        df = collections.Counter()
        for d in docs:
            df.update(set(d))
        n = len(docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.k1, self.b = k1, b

    def scores(self, q, docs):
        avg = np.mean([len(d) for d in docs]) or 1.0
        out = np.zeros(len(docs))
        for j, d in enumerate(docs):
            tf, L = collections.Counter(d), len(d)
            out[j] = sum(self.idf.get(w, 0.0) * tf[w] * (self.k1 + 1) / (tf[w] + self.k1 * (1 - self.b + self.b * L / avg))
                         for w in q if w in tf)
        return out


def recall(golds, got):
    got = set(got)
    return max(len(got & set(g)) / len(g) for g in golds)


# The agent of the second view, as the script describes it: the question is rewritten into five
# sub-queries, each sub-query is searched (three paragraphs each), a model reranks the fifteen,
# and the answer reads the best three. A retry runs the rewrite and the rerank once more, on the
# next fifteen paragraphs. Tokens are counted, not priced (output tokens cost more: left out,
# which favours the agent), and no system prompt or tool definition is counted for anyone.
SUB, PER, FINAL = 5, 3, 3
RANK_OUT = 2  # tokens the reranker writes per paragraph (its number in the new order)

# The two questions the film shows (one paper each, chosen among the 800 for a clean section tree):
# the first has its evidence in one paragraph, the second in two sections; for the second, none of
# BM25, plain embeddings or embeddings with headings finds all of it in its top 5.
EXAMPLES = {"one": ("1806.04511", "what dataset was used for training?"),
            "two": ("1705.01265", "Which hyperparameters were varied in the experiments on the four tasks?")}

METHODS = {"bm25": "BM25", "dense": "embeddings", "headings": "embeddings, heading path in each chunk",
           "filter": "best-matching heading first, then embeddings inside it",
           "filter-best-paragraph": "section of the best paragraph first", "filter-section-text": "section text matched first"}


def shape(units, golds):
    """What the answer needs, read from the smallest evidence set among the annotators (the
    first on a tie): one paragraph, several paragraphs of one section, or several sections."""
    g = min(golds, key=len)
    if len(g) == 1:
        return "one"
    return "one-section" if len({tuple(units[i][0]) for i in g}) == 1 else "sections"


def evaluate():
    from embed import embed
    from tokenizers import Tokenizer

    raw, papers, Q, dropped = load()
    tok = Tokenizer.from_file(str(O200K))
    ntok = lambda texts: [len(e.ids) for e in tok.encode_batch(list(texts))]  # noqa: E731

    all_units = [(pid, i, path, t) for pid, p in papers.items() for i, (path, t) in enumerate(p["units"])]
    texts = [t for *_, t in all_units]
    E_plain = embed(texts)
    E_path = embed([" > ".join(path) + "\n" + t for _, _, path, t in all_units])
    heads = sorted({(pid, tuple(path)) for pid, _, path, _ in all_units})
    E_head = embed([" > ".join(h) for _, h in heads])
    sec_text = collections.defaultdict(list)
    for pid, i, path, t in all_units:
        sec_text[(pid, tuple(path))].append(t)
    sec_keys = sorted(sec_text)
    E_sec = embed([" > ".join(h) + "\n" + " ".join(sec_text[(pid, h)]) for pid, h in sec_keys])
    E_q = embed([q["q"] for q in Q], query=True)
    T = ntok(texts)
    QT = ntok([q["q"] for q in Q])
    row = {(pid, i): r for r, (pid, i, _, _) in enumerate(all_units)}
    head_vec = {h: E_head[r] for r, h in enumerate(heads)}
    sec_vec = {k: E_sec[r] for r, k in enumerate(sec_keys)}
    bm = BM25([words(t) for t in texts])

    out = []
    for qi, q in enumerate(Q):
        pid, units = q["paper"], papers[q["paper"]]["units"]
        rows = [row[(pid, i)] for i in range(len(units))]
        toks = np.array([T[r] for r in rows])
        s = {"bm25": bm.scores(words(q["q"]), [words(u[1]) for u in units]),
             "dense": E_plain[rows] @ E_q[qi], "headings": E_path[rows] @ E_q[qi]}
        paths = list(dict.fromkeys(tuple(u[0]) for u in units))
        h_score = {h: float(head_vec[(pid, h)] @ E_q[qi]) for h in paths}
        best = {h: max(float(s["headings"][i]) for i in range(len(units)) if tuple(units[i][0]) == h) for h in paths}
        t_score = {h: float(sec_vec[(pid, h)] @ E_q[qi]) for h in paths}

        def routed(score):
            """Sections in the order of ``score``; inside one, paragraphs by similarity (path included)."""
            return np.array(sorted(range(len(units)), key=lambda i: (-score[tuple(units[i][0])], -s["headings"][i])))

        orders = {m: np.argsort(-s[m], kind="stable") for m in ("bm25", "dense", "headings")}
        orders |= {"filter": routed(h_score), "filter-best-paragraph": routed(best), "filter-section-text": routed(t_score)}
        out.append({"q": q, "units": units, "toks": toks, "qtok": QT[qi], "orders": orders, "scores": s, "h_score": h_score,
                    "top_heading": max(paths, key=lambda h: h_score[h]),
                    "sections": min(len({tuple(units[i][0]) for i in g}) for g in q["golds"]),
                    "shape": shape(units, q["golds"])})
    return papers, Q, dropped, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()
    papers, Q, dropped, res = evaluate()
    n = len(res)
    mean = lambda xs: float(np.mean(xs))  # noqa: E731

    curves = {}
    for m in METHODS:
        curves[m] = [{"k": k, "recall": round(mean([recall(r["q"]["golds"], r["orders"][m][:k]) for r in res]), 4),
                      "tokens": round(mean([r["toks"][r["orders"][m][:k]].sum() for r in res]), 1)} for k in KS]
    at = lambda m, k: next(c for c in curves[m] if c["k"] == k)  # noqa: E731
    doc = mean([r["toks"].sum() for r in res])
    qtok = mean([r["qtok"] for r in res])
    ev_share = mean([min(r["toks"][g].sum() for g in r["q"]["golds"]) / r["toks"].sum() for r in res])
    all_found = {k: [recall(r["q"]["golds"], r["orders"]["headings"][:k]) == 1 for r in res] for k in (3, 5)}
    one = [r for r in res if r["sections"] == 1]
    many = [r for r in res if r["sections"] > 1]
    by_shape = {s: [r for r in res if r["shape"] == s] for s in ("one", "one-section", "sections")}
    route_hit = mean([any(tuple(r["units"][i][0]) == r["top_heading"] for g in r["q"]["golds"] for i in g) for r in res])

    # the agent, hop by hop (mean tokens per question)
    head = lambda r, a, b: r["toks"][r["orders"]["headings"][a:b]].sum()  # noqa: E731
    base = mean([r["qtok"] + head(r, 0, FINAL) for r in res])
    rewrite = mean([r["qtok"] + SUB * r["qtok"] for r in res])
    rerank = mean([r["qtok"] + head(r, 0, SUB * PER) + SUB * PER * RANK_OUT for r in res])
    answer = base
    retry = mean([r["qtok"] + SUB * r["qtok"] + r["qtok"] + head(r, SUB * PER, 2 * SUB * PER) + SUB * PER * RANK_OUT for r in res])
    agent = rewrite + rerank + answer
    # what a plain top k reads for the agent's tokens
    k_same = max(c["k"] for c in curves["headings"] if c["tokens"] + qtok <= agent)
    same = at("headings", k_same)

    def example(pid, text):
        r = next(r for r in res if r["q"]["paper"] == pid and r["q"]["q"] == text)
        units = r["units"]
        paths = list(dict.fromkeys(tuple(u[0]) for u in units))
        gold = min(r["q"]["golds"], key=len)
        return {"paper": pid, "title": papers[pid]["title"], "question": text, "question_id": r["q"]["id"],
                "sections": [{"path": list(h), "paragraphs": [i for i, u in enumerate(units) if tuple(u[0]) == h],
                              "heading_score": round(r["h_score"][h], 4)} for h in paths],
                "tokens": [int(t) for t in r["toks"]], "gold": gold, "golds": r["q"]["golds"],
                "rank": {m: [int(i) for i in r["orders"][m][:10]] for m in ("headings", "dense", "bm25", "filter")},
                "top_heading": list(r["top_heading"]),
                "recall": {m: {k: recall(r["q"]["golds"], r["orders"][m][:k]) for k in (3, 5)} for m in ("headings", "dense", "filter")}}

    def sub(rs, k):
        """The baseline's curve on a subset of the questions: k, recall, tokens."""
        return {"k": k, "recall": round(mean([recall(r["q"]["golds"], r["orders"]["headings"][:k]) for r in rs]), 4),
                "tokens": round(mean([r["toks"][r["orders"]["headings"][:k]].sum() for r in rs]), 1)}
    facts = {
        "source": {"dataset": "QASPER v0.3, dev split", "papers": len(papers), "questions_kept": n,
                   "papers_with_questions": len({r["q"]["paper"] for r in res}), "dropped_annotations": dict(dropped),
                   "embedder": "BAAI/bge-small-en-v1.5", "tokenizer": "o200k"},
        "methods": METHODS, "curves": curves,
        "doc_tokens": round(doc, 1), "question_tokens": round(qtok, 2), "evidence_share": round(ev_share, 4),
        "all_found": {str(k): round(mean(v), 4) for k, v in all_found.items()},
        "one_section": round(len(one) / n, 4),
        "recall5_one_section": round(mean([recall(r["q"]["golds"], r["orders"]["headings"][:5]) for r in one]), 4),
        "recall5_many_sections": round(mean([recall(r["q"]["golds"], r["orders"]["headings"][:5]) for r in many]), 4),
        "heading_route_hit": round(route_hit, 4),
        "shapes": {s: {"questions": len(rs), **{f"recall{k}": round(mean([recall(r["q"]["golds"], r["orders"]["headings"][:k])
                                                                              for r in rs]), 4) for k in (3, 5)}}
                   for s, rs in by_shape.items()},
        "curve_sections": [sub(by_shape["sections"], k) for k in KS],
        "all_found_rows": "".join("1" if recall(r["q"]["golds"], r["orders"]["headings"][:3]) == 1 else "0" for r in res),
        "examples": {key: example(*v) for key, v in EXAMPLES.items()},
        "agent": {"sub": SUB, "per": PER, "final": FINAL, "rewrite": round(rewrite, 1), "rerank": round(rerank, 1),
                  "answer": round(answer, 1), "retry": round(retry, 1), "total": round(agent, 1),
                  "total_retry": round(agent + retry, 1), "baseline": round(base, 1),
                  "ratio": round(agent / base, 2), "ratio_retry": round((agent + retry) / base, 2),
                  "k_same_tokens": k_same, "recall_same_tokens": same["recall"], "calls": [1, 3, 5]},
    }
    print(json.dumps({k: v for k, v in facts.items() if k not in ("curves", "examples", "all_found_rows", "curve_sections")},
                     indent=1))
    for key, e in facts["examples"].items():
        print(key, e["title"], "|", e["question"], "| gold", e["gold"], "| top5", e["rank"]["headings"][:5], "| recall", e["recall"])
    for m in METHODS:
        print(f"{m:22s}", "  ".join(f"k{c['k']}:{c['recall']:.3f}/{c['tokens']:.0f}" for c in curves[m] if c["k"] in (1, 3, 5, 10, 15, 19, 20, 30, 50)))
    if not args.report:
        (HERE / "facts.json").write_text(json.dumps(facts, indent=1) + "\n")
    return res


if __name__ == "__main__":
    main()
