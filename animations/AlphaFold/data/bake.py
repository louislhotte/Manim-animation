"""bake.py: every number and every atom the AlphaFold film draws, from the raw files.

    ~/.cache/manimx/venv/bin/python data/bake.py      # -> data/protein.npz, data/facts.json

Inputs (``data/raw/``, downloaded on 29 Nov 2026, see README "Sources"):

  * ``6Y4F.pdb``: the crystal structure of CASP14 target T1049, the receptor-binding
    domain of the adhesin MrpH of *Proteus mirabilis* (X-ray, 1.75 A; Jiang et al.,
    PLoS Pathogens 2020). Residues 25-158 are the 134 residues CASP scored (T1049-D1).
  * ``T1049TS427_1.pdb``: AlphaFold2's model 1 for T1049, as submitted to CASP14
    (group 427), from predictioncenter.org. Its B-factor column is AlphaFold's own
    estimate of its error, in angstroms.
  * ``casp14_T1049-D1_results.txt``: CASP14's official table for T1049-D1 (model 1
    of the 111 groups).
  * ``T1049_uniref.a3m``, ``T1049_env.a3m``: the alignment of the sequence with its
    relatives that the ColabFold MMseqs2 server returns (UniRef30 and environmental
    databases): the kind of input AlphaFold reads.

Nothing is tuned: what the film shows is what these files hold, and the asserts at
the end are the facts the narration states.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"

THREE = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E", "GLY": "G",
         "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S",
         "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V"}  # fmt: skip
N_RES = 134  # T1049-D1: residues 1-134 of the target (6Y4F 25-158)
OFFSET = 24  # 6Y4F numbering = target numbering + 24


# ---- reading ------------------------------------------------------------------ #
def read_pdb(path, first, last, offset=0):
    """Heavy atoms of chain A (first altloc), keyed by target residue number."""
    res = {}
    for line in Path(path).read_text().splitlines():
        if not line.startswith("ATOM"):
            continue
        if line[21] not in ("A", " "):
            continue
        if line[16] not in (" ", "A"):
            continue
        name, elem = line[12:16].strip(), line[76:78].strip() or line[12:14].strip()
        if elem == "H":
            continue
        num = int(line[22:26]) - offset
        if not first <= num <= last:
            continue
        r = res.setdefault(num, {"name": line[17:20], "atoms": {}, "b": float(line[60:66])})
        r["atoms"][name] = (np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])]), elem)
    return res


def zinc(path):
    for line in Path(path).read_text().splitlines():
        if line.startswith("HETATM") and line[12:16].strip() == "ZN":
            return np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
    raise ValueError("no zinc")


def backbone(res, name):
    return np.array([res[i]["atoms"][name][0] for i in range(1, N_RES + 1)])


# ---- superposition and scores --------------------------------------------------- #
def kabsch(P, Q):
    """R, t so that P @ R.T + t best fits Q (least squares)."""
    pc, qc = P.mean(0), Q.mean(0)
    H = (P - pc).T @ (Q - qc)
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1.0, 1.0, d])
    R = Vt.T @ D @ U.T
    return R, qc - pc @ R.T


def gdt(P, Q, cutoffs=(1.0, 2.0, 4.0, 8.0)):
    """GDT as CASP defines it: for each cutoff, the largest share of residues that
    one superposition brings within it, found here like LGA does, by growing many
    seed superpositions (every window of 3 to 134 residues) and iterating."""
    n = len(P)
    seeds = [np.arange(a, a + w) for w in (3, 4, 5, 7, 10, 14, 20, 30, 45, 67, 100, n) for a in range(0, n - w + 1, max(1, w // 4))]
    best = {}
    for c in cutoffs:
        top, top_set = 0, None
        for seed in seeds:
            sel = seed
            for _ in range(30):
                R, t = kabsch(P[sel], Q[sel])
                dev = np.linalg.norm(P @ R.T + t - Q, axis=1)
                new = np.flatnonzero(dev < c)
                if len(new) > top:
                    top, top_set = len(new), new
                if len(new) < 3 or np.array_equal(new, sel):
                    break
                sel = new
        best[c] = (top / n, top_set)
    ts = 100 * np.mean([best[c][0] for c in cutoffs])
    return ts, best


# ---- secondary structure (the DSSP rules, backbone only) -------------------------- #
def dssp(res):
    N, CA, C, O = (backbone(res, k) for k in ("N", "CA", "C", "O"))
    n = len(N)
    H = N.copy()
    for i in range(1, n):  # the amide hydrogen, opposite the previous carbonyl
        v = C[i - 1] - O[i - 1]
        H[i] = N[i] + v / np.linalg.norm(v)
    d = lambda a, b: np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)  # noqa: E731
    # E(i -> j): C=O of i accepts from N-H of j
    E = 0.084 * 332 * (1 / d(O, N) + 1 / d(C, H) - 1 / d(O, H) - 1 / d(C, N))
    hb = E < -0.5
    np.fill_diagonal(hb, False)
    hb[:, 0] = False  # residue 1 has no amide hydrogen
    for k in (-1, 1):
        hb[np.arange(n)[max(0, -k):n - max(0, k)], np.arange(n)[max(0, k):n - max(0, -k)]] = False
    ss = np.array(["C"] * n)
    turn4 = np.array([i + 4 < n and hb[i, i + 4] for i in range(n)])
    for i in range(1, n - 4):
        if turn4[i - 1] and turn4[i]:
            ss[i:i + 4] = "H"
    bridge = np.zeros(n, bool)
    partner = {}
    for i in range(1, n - 1):
        for j in range(1, n - 1):
            if abs(i - j) < 3:
                continue
            par = (hb[i - 1, j] and hb[j, i + 1]) or (hb[j - 1, i] and hb[i, j + 1])
            anti = (hb[i, j] and hb[j, i]) or (hb[i - 1, j + 1] and hb[j - 1, i + 1])
            if par or anti:
                bridge[i] = True
                partner.setdefault(i, set()).add(j)
    for i in range(n):
        if bridge[i] and ss[i] != "H":
            ss[i] = "E"
    # a bulge of one residue between two strand residues is still the strand
    for i in range(1, n - 1):
        if ss[i] == "C" and ss[i - 1] == "E" and ss[i + 1] == "E":
            ss[i] = "E"
    # isolated bridges are not drawn as arrows
    out = ss.copy()
    i = 0
    while i < n:
        j = i
        while j < n and ss[j] == ss[i]:
            j += 1
        if ss[i] == "E" and j - i < 3:
            out[i:j] = "C"
        if ss[i] == "H" and j - i < 4:
            out[i:j] = "C"
        i = j
    return "".join(out), hb


def runs(ss, kind):
    out, i = [], 0
    while i < len(ss):
        j = i
        while j < len(ss) and ss[j] == ss[i]:
            j += 1
        if ss[i] == kind:
            out.append((i, j))  # residues i .. j-1 (0-based)
        i = j
    return out


# ---- the alignment ------------------------------------------------------------- #
AA = "ARNDCQEGHILKMFPSTWYV-"


def read_a3m(path):
    seqs, cur = [], None
    for line in Path(path).read_text().splitlines():
        if line.startswith(">"):
            if cur is not None:
                seqs.append(cur)
            cur = ""
        elif cur is not None:
            cur += "".join(c for c in line.strip() if not c.islower())  # insertions dropped
    if cur:
        seqs.append(cur)
    return seqs


def coevolution(msa):
    """Mutual information between columns, with the average-product correction and
    sequence weights (sequences 80 % identical share one vote): the classic signal
    that residues in contact change together."""
    X = np.array([[AA.index(c) if c in AA else 20 for c in s] for s in msa])
    m, L = X.shape
    ident = (X[:, None, :] == X[None, :, :]).mean(2)
    w = 1.0 / (ident >= 0.8).sum(1)
    neff = w.sum()
    q, lam = 21, 0.5
    f1 = np.zeros((L, q))
    for a in range(q):
        f1[:, a] = (w[:, None] * (X == a)).sum(0)
    f1 = (f1 + lam / q) / (neff + lam)
    oh = np.zeros((m, L, q))
    oh[np.arange(m)[:, None], np.arange(L)[None, :], X] = 1
    f2 = np.einsum("s,sia,sjb->ijab", w, oh, oh)
    f2 = (f2 + lam / q**2) / (neff + lam)
    mi = (f2 * np.log(f2 / (f1[:, None, :, None] * f1[None, :, None, :]))).sum((2, 3))
    np.fill_diagonal(mi, 0)
    mean = mi.sum(1) / (L - 1)
    apc = mi - np.outer(mean, mean) / (mi.sum() / (L * (L - 1)))
    np.fill_diagonal(apc, 0)
    return apc, neff, X


def main():
    xtal = read_pdb(RAW / "6Y4F.pdb", 1, N_RES, OFFSET)
    model = read_pdb(RAW / "T1049TS427_1.pdb", 1, N_RES)
    assert sorted(xtal) == sorted(model) == list(range(1, N_RES + 1)), "residue sets differ"
    seq = "".join(THREE[xtal[i]["name"]] for i in range(1, N_RES + 1))
    assert seq == "".join(THREE[model[i]["name"]] for i in range(1, N_RES + 1))
    zn = zinc(RAW / "6Y4F.pdb")

    ca_x, ca_m = backbone(xtal, "CA"), backbone(model, "CA")

    # GDT: AlphaFold's model against the crystal, as CASP scores it
    ts, best = gdt(ca_m, ca_x)
    # the superposition the film uses: the one that brings most residues within 4 A
    R, t = kabsch(ca_m[best[4.0][1]], ca_x[best[4.0][1]])
    place = lambda p: p @ R.T + t  # noqa: E731  model -> crystal frame
    dev = np.linalg.norm(place(ca_m) - ca_x, axis=1)
    R_all, t_all = kabsch(ca_m, ca_x)
    rmsd_all = float(np.sqrt((np.linalg.norm(ca_m @ R_all.T + t_all - ca_x, axis=1) ** 2).mean()))
    tail = np.arange(N_RES - 5, N_RES)  # the last five residues: the loose end
    body = np.setdiff1d(np.arange(N_RES), tail)
    R_b, t_b = kabsch(ca_m[body], ca_x[body])
    rmsd_body = float(np.sqrt((np.linalg.norm(ca_m[body] @ R_b.T + t_b - ca_x[body], axis=1) ** 2).mean()))
    core = dev < 2.0
    R_c, t_c = kabsch(ca_m[core], ca_x[core])
    rmsd_core = float(np.sqrt((np.linalg.norm(ca_m[core] @ R_c.T + t_c - ca_x[core], axis=1) ** 2).mean()))

    # one frame for everything: the crystal's centre, its long axis along x
    c0 = ca_x.mean(0)
    _, _, Vt = np.linalg.svd(ca_x - c0)
    B = Vt.copy()
    if np.linalg.det(B) < 0:
        B[2] *= -1
    frame = lambda p: (np.asarray(p) - c0) @ B.T  # noqa: E731

    ss_x, hb_x = dssp(xtal)
    ss_m, _ = dssp(model)

    # atoms for the ball-and-stick pictures (crystal) and the zinc site
    def atoms_of(res, i, where):
        r = res[i]
        names = list(r["atoms"])
        xyz = np.array([where(r["atoms"][k][0]) for k in names])
        return {"name": r["name"], "atoms": names, "elem": [r["atoms"][k][1] for k in names], "xyz": xyz.round(3).tolist()}

    his = [72 - OFFSET, 74 - OFFSET, 117 - OFFSET]  # the zinc ligands in 6Y4F
    ligand = {72: "NE2", 74: "ND1", 117: "ND1"}
    zn_d = {i: float(np.linalg.norm(xtal[i]["atoms"][ligand[i + OFFSET]][0] - zn)) for i in his}
    assert all(1.9 < d < 2.4 for d in zn_d.values()), zn_d
    # AlphaFold never saw the zinc: where are its three histidines?
    R_s, t_s = kabsch(ca_m[core], ca_x[core])
    his_m = {i: float(np.linalg.norm(model[i]["atoms"][ligand[i + OFFSET]][0] @ R_s.T + t_s - zn)) for i in his}

    # amino acids for the "same backbone, own side chain" picture
    showcase = {}
    for letter in "GSKW":
        for i in range(1, N_RES + 1):
            r = xtal[i]
            want = {"G": 4, "S": 6, "K": 9, "W": 14}[letter]
            if THREE[r["name"]] == letter and len(r["atoms"]) == want:
                showcase[letter] = (i, atoms_of(xtal, i, frame))
                break
    assert set(showcase) == set("GSKW"), showcase.keys()

    # distance maps (C-alpha), and contacts (C-beta, or C-alpha for glycine, < 8 A)
    def cb(res):
        return np.array([res[i]["atoms"].get("CB", res[i]["atoms"]["CA"])[0] for i in range(1, N_RES + 1)])

    dmap_m = np.linalg.norm(ca_m[:, None] - ca_m[None], axis=2)
    dmap_x = np.linalg.norm(ca_x[:, None] - ca_x[None], axis=2)
    cbx = cb(xtal)
    contact = np.linalg.norm(cbx[:, None] - cbx[None], axis=2) < 8.0

    # the alignment and its coevolution
    msa = read_a3m(RAW / "T1049_uniref.a3m") + read_a3m(RAW / "T1049_env.a3m")[1:]
    assert msa[0] == seq, "the alignment's first row is the query"
    assert all(len(s) == N_RES for s in msa)
    apc, neff, X = coevolution(msa)
    pairs = [(apc[i, j], i, j) for i in range(N_RES) for j in range(i + 6, N_RES)]
    pairs.sort(reverse=True)
    top = pairs[: N_RES // 5]
    precision = float(np.mean([contact[i, j] for _, i, j in top]))
    # random pairs at the same separations are in contact this often
    sep = np.array([[abs(i - j) >= 6 for j in range(N_RES)] for i in range(N_RES)])
    base = float(contact[np.triu(sep)].mean())
    # rows of the alignment by identity to the query, gappy rows last
    ident = np.array([(np.array(list(s)) == np.array(list(seq))).mean() for s in msa])
    cover = np.array([1 - s.count("-") / N_RES for s in msa])
    order = np.lexsort((-ident, cover < 0.7))

    # the zinc histidines across the relatives (the query row left out): together or not at all
    zcols = [h - 1 for h in his]
    H = AA.index("H")
    rel = X[1:]
    present = (rel[:, zcols] != 20).all(1)
    allh = present & (rel[:, zcols] == H).all(1)
    noneh = present & (rel[:, zcols] != H).all(1)
    mixed = present & ~allh & ~noneh
    group = np.where(allh, 0, np.where(noneh, 1, np.where(mixed, 2, 3)))  # 3: a gap at one of them
    rel_order = np.lexsort((-ident[1:], group)) + 1  # rows of X, grouped, most similar first
    zinc_groups = {"relatives": int(len(rel)), "cover_all_three": int(present.sum()), "all_his": int(allh.sum()),
                   "no_his": int(noneh.sum()), "mixed": int(mixed.sum()), "gap": int((group == 3).sum())}  # fmt: skip

    # the pair the film shows: the strongest coevolving pair that is a contact,
    # and how its letters look across the alignment
    shown = next((i, j) for _, i, j in pairs if contact[i, j])

    # the official CASP table
    rows = []
    for line in (RAW / "casp14_T1049-D1_results.txt").read_text().splitlines():
        parts = line.split()
        if len(parts) > 6 and parts[1].startswith("T1049TS"):
            rows.append({"group": parts[3], "num": parts[2], "gdt_ts": float(parts[4])})
    gdts = np.array([r["gdt_ts"] for r in rows])
    af = next(r for r in rows if r["num"] == "427")

    # Levinthal's count, for 134 residues with three shapes each
    log_shapes = N_RES * math.log10(3)
    years = 10 ** (log_shapes - 12) / (365.25 * 24 * 3600)  # at a trillion a second
    AFDB = 214_684_311  # EMBL-EBI, 28 Jul 2022
    PDB_2022 = 193_368  # RCSB search: entries released by 28 Jul 2022 (queried 29 Nov 2026)
    PDB_2020 = 171_391  # ... by 30 Nov 2020, when the CASP14 results were announced

    facts = {
        "sequence": seq,
        "n_res": N_RES,
        "ss_crystal": ss_x,
        "ss_model": ss_m,
        "helices": runs(ss_x, "H"),
        "strands": runs(ss_x, "E"),
        "gdt_ts_computed": round(float(ts), 2),
        "gdt_cutoffs": {str(c): round(100 * best[c][0], 2) for c in best},
        "gdt_ts_official": af["gdt_ts"],
        "rmsd_all_ca": round(rmsd_all, 2),
        "rmsd_core_ca": round(rmsd_core, 2),
        "rmsd_without_tail": round(rmsd_body, 2),
        "tail_residues": [int(i) + 1 for i in tail],
        "core_residues": int(core.sum()),
        "worst_residues": [int(i) + 1 for i in np.argsort(-dev)[:6]],
        "worst_dev": [round(float(d), 1) for d in np.sort(dev)[::-1][:6]],
        "casp_groups": len(rows),
        "casp_next_best": float(np.sort(gdts)[-2]),
        "casp_next_groups": [r["group"] for r in rows if r["gdt_ts"] == np.sort(gdts)[-2]],
        "casp_median": float(np.median(gdts)),
        "zinc_histidines": [i for i in his],
        "zinc_ligand_dist_crystal": {str(k): round(v, 2) for k, v in zn_d.items()},
        "zinc_ligand_dist_alphafold": {str(k): round(v, 2) for k, v in his_m.items()},
        "msa_rows": len(msa),
        "msa_neff80": round(float(neff), 1),
        "coevo_top_l5_precision": round(precision, 2),
        "contact_base_rate": round(base, 3),
        "zinc_columns": zinc_groups,
        "coevo_pair": [int(shown[0]) + 1, int(shown[1]) + 1],
        "coevo_pair_rank": next(k for k, (_, i, j) in enumerate(pairs) if (i, j) == shown) + 1,
        "coevo_pair_dist_ca": round(float(dmap_x[shown]), 1),
        "levinthal_log10": round(log_shapes, 2),
        "levinthal_years_log10": round(math.log10(years), 1),
        "pdb_entries_2022_07_28": PDB_2022,
        "pdb_entries_2020_11_30": PDB_2020,
        "afdb_2022": AFDB,
        "afdb_over_pdb": round(AFDB / PDB_2022),
        "showcase": {k: v[0] for k, v in showcase.items()},
        "model_error_estimate_median": round(float(np.median([model[i]["b"] for i in range(1, N_RES + 1)])), 2),
    }

    # ---- the facts the film states ---------------------------------------------- #
    assert af["group"] == "AlphaFold2" and af["gdt_ts"] == 93.10
    assert abs(ts - af["gdt_ts"]) < 1.0, (ts, af["gdt_ts"])  # our GDT agrees with CASP's
    assert gdts.max() == af["gdt_ts"] and facts["casp_next_best"] == 71.27 and len(rows) == 111
    assert ss_x.count("H") >= 10 and ss_x.count("E") >= 30, ss_x
    assert round(log_shapes) == 64
    assert rmsd_body < 0.95 and dev[tail].min() > 5.0  # "apart from the loose tail, within 0.9 A"
    assert 1100 <= facts["afdb_over_pdb"] <= 1120
    assert zinc_groups["all_his"] == 198 and zinc_groups["no_his"] == 28 and zinc_groups["relatives"] == 292, zinc_groups
    print(json.dumps({k: v for k, v in facts.items() if k not in ("sequence",)}, indent=1))

    np.savez_compressed(
        HERE / "protein.npz",
        ca_xtal=frame(ca_x),
        ca_model=frame(place(ca_m)),
        n_model=frame(place(backbone(model, "N"))),
        c_model=frame(place(backbone(model, "C"))),
        o_xtal=frame(backbone(xtal, "O")),
        o_model=frame(place(backbone(model, "O"))),
        dev=dev,
        err_model=np.array([model[i]["b"] for i in range(1, N_RES + 1)]),
        dmap_model=dmap_m,
        dmap_xtal=dmap_x,
        contact=contact,
        coevo=apc,
        msa=X[order],
        msa_raw=X,
        msa_zinc_order=np.concatenate([[0], rel_order]),
        msa_zinc_group=np.concatenate([[0], group[rel_order - 1]]),
        msa_ident=ident[order],
        gdts=gdts,
        zinc=frame(zn),
    )
    side = {"zinc": frame(zn).round(3).tolist(),
            "histidines": {str(i): atoms_of(xtal, i, frame) for i in his},
            "histidines_model": {str(i): atoms_of(model, i, lambda p: frame(place(p))) for i in his},
            "showcase": {k: v[1] for k, v in showcase.items()}}  # fmt: skip
    (HERE / "facts.json").write_text(json.dumps({**facts, "atoms": side}, indent=1) + "\n")
    print("-> data/protein.npz, data/facts.json")


if __name__ == "__main__":
    main()
