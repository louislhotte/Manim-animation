"""bake.py: every number the film shows or says, taken from the published files.

Nothing here runs a model. The film is about two checkpoints of 63 GB and 258 GB;
what is read is what Mistral published *around* the weights, plus the first bytes of
each weight file:

  * ``params.json`` of both repositories (the architecture, as the loader reads it);
  * the header of every ``.safetensors`` shard: a safetensors file starts with 8 bytes
    (the length n) and n bytes of JSON naming every tensor with its dtype and shape.
    Two HTTP range requests per shard, 17 shards, 13 MB in all, no weights;
  * the two model cards (``README.md``) and the licence (``LICENSE.md``);
  * four pages of Artificial Analysis as they stood when they were fetched.

From the shapes the parameters are counted, per kind of layer, and the counts are
checked against the cards (422.1B / 24.1B and 95.2B / 6.7B). The meaning of the four
letters of ``hybrid_layer_pattern`` is not written down in the cards: it is proven
here on the weights (every M has the tensors of a Gated DeltaProduct layer, every *
those of an indexer, and so on).

    python3 bake.py            # data/ -> facts.json (what the film imports)
    python3 bake.py --fetch    # download what is missing into data/ first

``data/`` is git-ignored (29 MB of headers and saved pages); ``facts.json`` is small
and tracked, so the film renders from the repository alone.
"""

from __future__ import annotations

import html
import json
import math
import re
import struct
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
REPOS = {
    "flash": ("mistralai/NemoChonk-Flash-422B-A24B-Preview", 13),
    "nano": ("mistralai/NemoChonk-Nano-95B-A7B-Preview", 4),
}
SMALL = ("params.json", "README.md", "LICENSE.md", "consolidated.safetensors.index.json")
AA = {
    "open": "models/open-source",
    "flash": "models/mistral-5-0-flash",
    "nano": "models/mistral-5-0-nano",
    "large4": "models/mistral-large-4",
}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


# ---- fetching (only with --fetch) ------------------------------------------- #
def _get(url, rng=None):
    headers = {"User-Agent": UA}
    if rng:
        headers["Range"] = f"bytes={rng[0]}-{rng[1]}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
        return r.read()


def fetch():
    for name, (repo, n) in REPOS.items():
        d = DATA / "hf" / name
        (d / "headers").mkdir(parents=True, exist_ok=True)
        base = f"https://huggingface.co/{repo}/resolve/main/"
        for f in SMALL:
            if not (d / f).exists():
                (d / f).write_bytes(_get(base + f))
                print("fetched", name, f)
        if not (d / "tree.json").exists():
            (d / "tree.json").write_bytes(_get(f"https://huggingface.co/api/models/{repo}/tree/main"))
        for i in range(1, n + 1):
            f = f"consolidated-{i:05d}-of-{n:05d}.safetensors"
            dst = d / "headers" / (f + ".header.json")
            if dst.exists():
                continue
            (ln,) = struct.unpack("<Q", _get(base + f, (0, 7)))
            assert ln < 64_000_000, ln
            raw = _get(base + f, (8, 8 + ln - 1))
            json.loads(raw)
            dst.write_bytes(raw)
            print("fetched header", name, f, ln, "bytes")
    seven = DATA / "hf" / "mistral7b" / "api.json"
    if not seven.exists():
        seven.parent.mkdir(parents=True, exist_ok=True)
        seven.write_bytes(_get("https://huggingface.co/api/models/mistralai/Mistral-7B-v0.1"))
    (DATA / "aa").mkdir(parents=True, exist_ok=True)
    new = False
    for key, path in AA.items():
        dst = DATA / "aa" / (path.replace("/", "_") + ".html")
        if not dst.exists():
            dst.write_bytes(_get("https://artificialanalysis.ai/" + path))
            new = True
            print("fetched", path)
    if new or not (DATA / "fetched.txt").exists():
        (DATA / "fetched.txt").write_text(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ\n"))


# ---- the weights' own table of contents --------------------------------------- #
def tensors(name):
    out = {}
    for f in sorted((DATA / "hf" / name / "headers").glob("*.json")):
        h = json.loads(f.read_text())
        h.pop("__metadata__", None)
        for k, v in h.items():
            assert k not in out, k
            out[k] = (v["dtype"], tuple(v["shape"]))
    return out


def gigabytes(name):
    """Where the bytes of a checkpoint are: the routed experts' 4-bit weights, their
    scales, and everything else."""
    by = Counter()
    for f in sorted((DATA / "hf" / name / "headers").glob("*.json")):
        h = json.loads(f.read_text())
        h.pop("__metadata__", None)
        for k, v in h.items():
            n = v["data_offsets"][1] - v["data_offsets"][0]
            if re.match(r"layers\.\d+\.experts\.\d+\.w\d\.weight$", k):
                assert v["dtype"] == "U8"
                by["expert_weights"] += n
            elif re.match(r"layers\.\d+\.experts\.\d+\.w\d\.weight_scale$", k):
                by["expert_scales"] += n
            else:
                by["rest"] += n
    return dict(by)


def nparams(key, dtype, shape):
    """Weights in a tensor. Quantisation scales are not weights; a U8 tensor is
    MXFP4-packed, two 4-bit weights to the byte."""
    if key.endswith("weight_scale") or "qscale" in key:
        return 0
    n = math.prod(shape) if shape else 1
    return n * 2 if dtype == "U8" else n


def kind(key, T):
    if key.startswith(("vision_", "patch_merger", "pre_mm")):
        return "vision"
    if key.startswith("mtp_"):
        return "mtp"
    if key.startswith("tok_embeddings"):
        return "embed_in"
    if key.startswith("output"):
        return "embed_out"
    m = re.match(r"layers\.(\d+)\.(.*)", key)
    if not m:
        return "other"
    layer, rest = m.groups()
    if rest.startswith("experts."):
        return "routed"
    if rest.startswith("shared_experts."):
        return "shared"
    if rest.startswith(("routed_expert_", "gate.", "router_biases", "shortcut_moe")):
        return "moe_glue"
    if rest.startswith("ffn."):
        return "dense"
    if rest.startswith("attention."):
        return "gdp" if f"layers.{layer}.attention.decay.A_log" in T else "sparse"
    return "other"


def count(name):
    T = tensors(name)
    P = json.loads((DATA / "hf" / name / "params.json").read_text())
    pat = P["hybrid_layer_pattern"]
    moe = P["moe"]
    G = Counter()
    for k, (dt, sh) in T.items():
        G[kind(k, T)] += nparams(k, dt, sh)

    # the four letters, proven on the tensors each sublayer really has
    seen = Counter()
    for p, c in enumerate(pat):
        gdp = f"layers.{p}.attention.decay.A_log" in T
        idx = f"layers.{p}.attention.indexer.wk.weight" in T
        if c == "M":
            assert gdp and not idx, p
        elif c == "*":
            assert idx and not gdp, p
        elif c == "-":
            assert f"layers.{p}.ffn.ffn.w1.weight" in T, p
        elif c == "E":  # stored with the mixer just before it
            assert pat[p - 1] in "M*" and f"layers.{p - 1}.experts.0.w1.weight" in T, p
        else:
            raise AssertionError(c)
        seen[c] += 1
    assert sum(seen.values()) == len(pat) == P["n_layers"]

    n_e, top, n_layers_e = moe["num_experts"], moe["num_experts_per_tok"], seen["E"]
    per_expert = G["routed"] // (n_layers_e * n_e)
    assert per_expert * n_layers_e * n_e == G["routed"]
    assert per_expert == 2 * moe["expert_hidden_dim"] * moe["expert_latent_dim"]
    first_e = pat.index("E") - 1
    sh = lambda key: T[key][1]
    shared_one = math.prod(sh(f"layers.{first_e}.shared_experts.w1.weight")) + math.prod(sh(f"layers.{first_e}.shared_experts.w2.weight"))
    dense_one = math.prod(sh("layers.1.ffn.ffn.w1.weight")) + math.prod(sh("layers.1.ffn.ffn.w2.weight"))
    assert sh(f"layers.{first_e}.routed_expert_down_proj.weight") == (moe["expert_latent_dim"], P["dim"])
    assert sh(f"layers.{first_e}.routed_expert_up_proj.weight") == (P["dim"], moe["expert_latent_dim"])
    assert sh(f"layers.{first_e}.experts.0.w1.weight") == (moe["expert_hidden_dim"], moe["expert_latent_dim"] // 2)  # packed
    assert sh(f"layers.{first_e}.shared_experts.w1.weight") == (moe["expert_hidden_dim"], P["dim"])
    assert sh(f"layers.{first_e}.gate.weight") == (n_e, P["dim"])

    # what the cards call the model: the text decoder (no vision tower, no MTP head)
    text = sum(G.values()) - G["vision"] - G["mtp"]
    active = text - G["routed"] + n_layers_e * top * per_expert

    card = (DATA / "hf" / name / "README.md").read_text()
    card_total = float(re.search(r"\| Total parameters \| ([\d.]+)B \|", card).group(1))
    card_active = float(re.search(r"\| Active parameters \| ([\d.]+)B \|", card).group(1))
    assert abs(text / 1e9 - card_total) / card_total < 0.002, (text, card_total)
    assert abs(active / 1e9 - card_active) / card_active < 0.012, (active, card_active)
    assert f"{n_e} routed experts (top-{top}) plus a shared expert" in card
    assert f"{len(pat)} sublayers" in card and "GDP linear-attention hybrid" in card
    assert "Jointly pretrained with NVIDIA through the Nemotron Coalition." in card

    index = json.loads((DATA / "hf" / name / "consolidated.safetensors.index.json").read_text())
    assert len(index["weight_map"]) == len(T)
    tree = json.loads((DATA / "hf" / name / "tree.json").read_text())
    shards = [e["size"] for e in tree if e["path"].endswith(".safetensors")]
    assert len(shards) == REPOS[name][1]
    assert abs(sum(shards) - index["metadata"]["total_size"]) < 20_000_000  # + headers

    # a few lines of the table of contents, as they stand in the headers
    toc = [[k, *T[k]] for k in (f"layers.{first_e}.{t}" for t in (
        "gate.weight", "routed_expert_down_proj.weight", "experts.0.w1.weight", "experts.0.w2.weight",
        "experts.511.w2.weight", "routed_expert_up_proj.weight", "shared_experts.w1.weight"))]
    toc_files = sorted({index["weight_map"][k] for k, _, _ in toc})  # the lines shown sit in these files
    for part in ("shortcut_moe_pre_norm.weight", "shortcut_moe_reader.read_logit"):  # names drawn in the wiring
        assert f"layers.{first_e}.{part}" in T, part

    dsa, gdp = P["dsa"], P["gdp"]
    assert P["max_position_embeddings"] == 1 << 20 and P["max_position_embeddings"] % dsa["topk"] == 0
    assert sh("layers.0.attention.wk.weight")[0] == gdp["num_householder"] * gdp["n_qk_heads"] * gdp["qk_head_dim"]
    return {
        "repo": REPOS[name][0],
        "card_total_b": card_total,
        "card_active_b": card_active,
        "dim": P["dim"],
        "pattern": pat,
        "letters": dict(seen),
        "mixers_without_ffn": sum(1 for p, c in enumerate(pat) if c in "M*" and (p + 1 == len(pat) or pat[p + 1] in "M*")),
        "experts": n_e,
        "top": top,
        "shared_experts": moe["num_shared_experts"],
        "latent": moe["expert_latent_dim"],
        "hidden": moe["expert_hidden_dim"],
        "per_expert": per_expert,
        "shared_expert": shared_one,
        "dense_ffn": dense_one,
        "params": {k: G[k] for k in ("routed", "shared", "moe_glue", "dense", "gdp", "sparse", "embed_in", "embed_out", "other", "vision", "mtp")},
        "text": text,
        "active": active,
        "tensors": len(T),
        "bytes": index["metadata"]["total_size"],
        "shards": shards,
        "context": P["max_position_embeddings"],
        "topk": dsa["topk"],
        "householder": gdp["num_householder"],
        "kv_heads": P["n_kv_heads"],
        "q_heads": P["n_heads"],
        "mtp_depth": P["mtp"]["depth"],
        "expert_format": moe["experts_fake_quant"],
        "toc": [[k, dt, list(shp)] for k, dt, shp in toc],
        "toc_files": [int(f.split("-")[1]) for f in toc_files],
        "gb": gigabytes(name),
        "first_moe_layer": first_e,
    }


# ---- the cards' benchmark tables ---------------------------------------------- #
def md_table(card, title):
    """Rows of the first markdown table after the heading ``title``."""
    body = card[card.index(title):]
    rows = []
    for line in body.splitlines()[1:]:
        if line.startswith("|"):
            rows.append([re.sub(r"\*\*|<br>.*", "", c).strip() for c in line.strip().strip("|").split("|")])
        elif rows:
            break
    return rows[0], rows[2:]


def cards():
    out = {}
    for name in REPOS:
        card = (DATA / "hf" / name / "README.md").read_text()
        out[name] = {}
        for key, title in (("intelligence", "### Artificial Analysis Intelligence Index"),
                           ("coding", "### Artificial Analysis Coding Agent Index"),
                           ("cyber", "### Artificial Analysis Cyber Index")):
            head, rows = md_table(card, title)
            total = rows[0]
            assert "total" in total[0], total
            out[name][key] = {"version": re.search(r"Index (v[\d.]+)", title + card[card.index(title):][:80]).group(1),
                              "models": head[1:], "total": total[1:]}
        assert "December 17, 2026: Initial release" in card
    lic = (DATA / "hf" / "flash" / "LICENSE.md").read_text()
    assert lic == (DATA / "hf" / "nano" / "LICENSE.md").read_text()
    quotes = [
        "This license is a modified version of the MIT license.",
        "operates a Model as a Service business",
        "exceeds 1 billion US dollars",
        "must enter into a separate commercial license with Mistral",
    ]
    for q in quotes:
        assert q in lic, q
    out["license_quotes"] = quotes
    return out


# ---- Artificial Analysis, as fetched -------------------------------------------- #
def page_text(key):
    t = (DATA / "aa" / (AA[key].replace("/", "_") + ".html")).read_text(errors="ignore")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def size_b(s):
    return float(s[:-1]) * (1000 if s.endswith("T") else 1)


def artificial_analysis():
    t = page_text("open")
    version = re.search(r"Intelligence Index (v[\d.]+)", t).group(1)
    start = t.index("Provider Benchmarks", t.index("Model Name Model Creator Intelligence")) + len("Provider Benchmarks")
    table = t[start:t.index("Artificial Analysis Get notified", start)]
    rows = []
    row = re.compile(r"(.+?) (\d+|-) (\d+|-) ([\d.]+[BT]) ([\d.]+B) active at inference time \S+ \$[\d.]+ \S+ \d+ 🤗(?: \+ \d+)? View")
    for m in row.finditer(table):
        who, score, _progress, params, active = m.groups()
        rows.append({"label": who.strip(), "score": None if score == "-" else int(score),
                     "params_b": size_b(params), "active_b": size_b(active)})
    assert len(rows) == 11, len(rows)  # the page shows 11 of its open-weight models

    def named(prefix):
        hits = [r for r in rows if r["label"].startswith(prefix)]
        assert len(hits) == 1, (prefix, hits)
        return hits[0]

    own = {}
    for key, title in (("flash", "Mistral 5 Flash"), ("nano", "Mistral 5 Nano"), ("large4", "Mistral Large 4")):
        p = page_text(key)
        assert re.search(r"Intelligence Index (v[\d.]+)", p).group(1) == version
        score = int(re.search(r"scores (\d+) on the Artificial Analysis Intelligence Index", p).group(1))
        params, active = re.search(rf"{title} has ([\d.]+[BT]) parameters \(([\d.]+B) active\)", p).groups()
        date = re.search(r"released on ([A-Z][a-z]+ \d+, \d{4})", p).group(1)
        own[key] = {"name": title, "score": score, "params_b": size_b(params), "active_b": size_b(active), "released": date}
        said = re.search(rf"{title} \(\w+\) is (?:in the |amongst the )([a-z ]+?)(?:,| and) ", p)
        own[key]["verdict"] = said.group(1) if said else None
    assert named("Mistral 5 Flash")["score"] == own["flash"]["score"]
    assert own["nano"]["released"] == own["flash"]["released"] == "December 17, 2026"
    assert own["large4"]["released"] == "October 29, 2026"

    names = {  # label on the page -> (name on screen, maker's country as commonly reported)
        "Kimi K3.1 Pro": "Kimi K3.1 Pro", "DeepSeek V4.1 Flash 1214": "DeepSeek V4.1 Flash",
        "Amazon Ergo": "Amazon Ergo", "Tencent Hy4": "Tencent Hy4", "Ling 3.2 Flash": "Ling 3.2 Flash",
        "Inkling 2 Small": "Inkling 2 Small", "Qwen4 35B A3B": "Qwen4 35B", "Beam 1.0": "Beam 1.0",
        "Nemotron 3.5 Super VL": "Nemotron 3.5 Super",
    }
    others = []
    for prefix, short in names.items():
        r = named(prefix)
        others.append({"name": short, "score": r["score"], "params_b": r["params_b"], "active_b": r["active_b"]})
    unscored = [r["label"] for r in rows if r["score"] is None]
    assert len(others) + 1 + len(unscored) == len(rows)
    return {"version": version, "fetched": (DATA / "fetched.txt").read_text().strip(),
            "others": others, "unscored": unscored, **own}


def main():
    if "--fetch" in sys.argv:
        fetch()
    facts = {"models": {n: count(n) for n in REPOS}, "cards": cards(), "aa": artificial_analysis()}
    seven = json.loads((DATA / "hf" / "mistral7b" / "api.json").read_text())
    assert seven["id"] == "mistralai/Mistral-7B-v0.1" and seven["createdAt"].startswith("2023-09")
    facts["mistral7b"] = {"params": seven["safetensors"]["total"], "created": seven["createdAt"][:10]}
    assert f"{facts['mistral7b']['params'] / 1e9:.1f}" == "7.2"
    f, n, aa = facts["models"]["flash"], facts["models"]["nano"], facts["aa"]

    # ---- what the narrator says, checked ---------------------------------- #
    assert f["letters"] == {"M": 40, "E": 36, "*": 12, "-": 4} and len(f["pattern"]) == 92
    assert f["experts"] == 512 and f["top"] == 10 and f["shared_experts"] == 1
    assert 0.96 < f["params"]["routed"] / f["text"] < 0.965  # "ninety six percent"
    assert f["top"] / f["experts"] < 0.02  # "under two percent of the experts"
    assert (f["dim"], f["latent"], f["hidden"]) == (5632, 1536, 7168)
    assert round(f["per_expert"] / 1e6) == 22 and round(f["shared_expert"] / 1e6) == 81
    assert f["context"] // f["topk"] == 512 and f["topk"] == 2048
    assert f["householder"] == 3 and f["tensors"] == 77432
    assert round(f["bytes"] / 1e9, 1) == 258.3 and round(n["bytes"] / 1e9, 1) == 63.3
    assert f["toc_files"] == [6, 7]
    half = [r["name"] for r in aa["others"] if r["params_b"] <= 0.55 * aa["large4"]["params_b"] and r["score"] > aa["large4"]["score"]]
    assert sorted(half) == ["DeepSeek V4.1 Flash", "Inkling 2 Small", "Ling 3.2 Flash"]  # "beaten by models half its size"
    assert facts["cards"]["flash"]["intelligence"]["total"][0] == "40.4" and facts["cards"]["nano"]["intelligence"]["total"][0] == "35.7"
    assert round(f["params"]["vision"] / 1e9, 1) == 1.7 and round(f["params"]["mtp"] / 1e9, 1) == 11.5
    assert 0.057 < f["card_active_b"] / f["card_total_b"] < 0.0575  # "about six percent"
    assert sum(f["gb"].values()) == f["bytes"] and f["gb"]["expert_weights"] * 8 == f["params"]["routed"] * 4  # 4 bits each
    assert [f"{f['gb'][k] / 1e9:.2f}" for k in ("expert_weights", "expert_scales", "rest")] == ["202.94", "12.68", "42.64"]
    assert (aa["large4"]["score"], aa["nano"]["score"], aa["flash"]["score"]) == (24, 33, 37)
    assert aa["large4"]["verdict"] == "bottom quartile of intelligence"
    assert aa["large4"]["params_b"] / aa["nano"]["params_b"] > 10  # "less than a tenth of the size"
    board = {r["name"]: r for r in aa["others"]}
    ahead = [r for r in aa["others"] if r["score"] > aa["flash"]["score"]]
    assert sorted(r["name"] for r in ahead) == ["DeepSeek V4.1 Flash", "Kimi K3.1 Pro"]
    assert all(r["params_b"] > aa["flash"]["params_b"] for r in ahead)  # "both are bigger"
    assert board["Kimi K3.1 Pro"]["score"] - aa["flash"]["score"] == 6 and board["Kimi K3.1 Pro"]["params_b"] == 2800
    assert max(aa["others"], key=lambda r: r["params_b"])["name"] == "Kimi K3.1 Pro"
    smaller = [r for r in aa["others"] if r["params_b"] < aa["large4"]["params_b"]]
    higher = [r for r in aa["others"] if r["score"] > aa["large4"]["score"]]
    assert len(smaller) == 7 and len(higher) == 6 and len(aa["others"]) == 9
    facts["said"] = {"smaller_than_large4": len(smaller), "higher_than_large4": len(higher), "others": len(aa["others"])}
    code = facts["cards"]["flash"]["coding"]
    assert code["models"][0].startswith("Mistral 5 Flash") and code["models"][1].startswith("DeepSeek V4.1 Flash")
    assert code["total"][:2] == ["43.1", "49.0"]

    (HERE / "facts.json").write_text(json.dumps(facts, indent=1) + "\n")
    B = 1e9
    print(f"Flash: {f['text'] / B:.3f}B text decoder (card {f['card_total_b']}B), {f['active'] / B:.3f}B active (card {f['card_active_b']}B)")
    print(f"       routed experts {f['params']['routed'] / B:.3f}B = {100 * f['params']['routed'] / f['text']:.2f} %, "
          f"per expert {f['per_expert']:,}, shared {f['shared_expert']:,}, dense {f['dense_ffn']:,}")
    print(f"Nano:  {n['text'] / B:.3f}B text decoder (card {n['card_total_b']}B), {n['active'] / B:.3f}B active (card {n['card_active_b']}B)")
    print(f"AA {aa['version']} ({aa['fetched']}): Large 4 {aa['large4']['score']}, Nano {aa['nano']['score']}, Flash {aa['flash']['score']}; "
          f"{len(aa['others'])} other open-weight models, unscored: {aa['unscored']}")
    print("wrote facts.json")


if __name__ == "__main__":
    main()
