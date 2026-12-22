"""bake.py: read a clone of github.com/anthropics/rattle and write facts.json.

Nothing from Rattle is built or run here (its compiler needs x86-64 Linux and a
bootstrap of four to six hours). Every fact of the film is either text copied from a
file of the repository, a count of its lines, or a number that one of its documents
prints. This script copies, counts and checks them, so that the film cannot drift
from the source:

    git clone --depth 1 https://github.com/anthropics/rattle data/rattle   # 0.97 GB
    python3 -I bake.py                       # reads data/rattle, writes facts.json
    python3 -I bake.py --repo /path/to/clone

``data/`` is git-ignored. The clone is read as data only: no file of it is imported
or executed (hence ``-I``, which keeps its folders off Python's path).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = "3237c1496"  # "Initial release", the only commit as of 21 Dec 2026


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def tracked(repo, sub="", links=False):
    """Tracked regular files under ``sub``. Symbolic links are skipped (many folders
    of the repository link to others, and a linked line must not count twice) unless
    ``links``: one example's own folder is counted with the files it links in."""
    out = []
    for name in git(repo, "ls-files", "-z", *([sub] if sub else [])).split("\0"):
        p = repo / name
        if name and p.is_file() and (links or not p.is_symlink()):
            out.append(name)
    return out


def n_lines(path):
    return path.read_bytes().count(b"\n")


def kind(name):
    """What a file is, by its extension and, for AnTT, by the folder it sits in
    (a crate keeps its definitions in specs/, its proofs in proofs/ and lemmas/)."""
    parts, ext = name.split("/"), Path(name).suffix
    if ext == ".rt":
        return "rattle"
    if ext == ".antt":
        for folder in ("proofs", "specs", "lemmas"):
            if folder in parts:
                return folder
        return "antt_other"
    return {".rs": "rust", ".lean": "lean"}.get(ext, "other")


def block(path, first, last_re):
    """Lines of ``path`` from the one matching ``first`` to the next one matching
    ``last_re``, as ``(first line number, [lines])``."""
    lines = path.read_text().split("\n")
    i = next(k for k, s in enumerate(lines) if re.search(first, s))
    j = next(k for k in range(i, len(lines)) if re.search(last_re, lines[k]))
    return i + 1, lines[i : j + 1]


def has(path, sentence):
    text = " ".join(path.read_text().split())
    assert " ".join(sentence.split()) in text, (str(path), sentence)
    return sentence


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", type=Path, default=HERE / "data" / "rattle")
    args = ap.parse_args()
    repo = args.repo.resolve()
    head = git(repo, "log", "-1", "--format=%H%n%cI%n%s").split("\n")
    assert head[0].startswith(COMMIT), head
    assert git(repo, "rev-list", "--count", "HEAD").strip() == "1"

    # ---- how big it is -------------------------------------------------------- #
    everything = tracked(repo)
    by_kind, total = Counter(), 0
    rattle_by_kind = Counter()
    for name in everything:
        n = n_lines(repo / name)
        total += n
        by_kind[kind(name)] += n
        if name.startswith("rattle/"):
            rattle_by_kind[kind(name)] += n
    links = len(git(repo, "ls-files", "-z").split("\0")) - 1 - len(everything)

    # ---- the function of scenes 1 and 2, its caller and the caller's proof ----- #
    vec = repo / "rattle/tests/programs/vec/vec/src/lib.rt"
    at_line, at = block(vec, r"pub fn at\(&self", r"^    \}$")
    assert at[1].strip() == "requires { index < length self.now }"
    assert at[2].strip() == "ensures { specs.IsAt self.now index result.now }"
    assert at[4].strip() == "unsafe { &*self.buffer.as_ptr().add(index) }"
    len_line, length = block(vec, r"pub fn len\(&self", r"^    \}$")
    assert length[1].strip() == "ensures { result ≡ length self.now }"
    is_at = repo / "rattle/tests/programs/vec/vec/specs/Elements.antt"
    assert "IsAt list index x = get_elem? list index ≡ some x" in is_at.read_text()

    app = repo / "rattle/tests/programs/vec/app/src/main.rt"
    loop_line, loop = block(app, r"while index < self\.children\.len\(\)", r"^        \}$")
    assert loop[1].strip() == "total += self.children.at(index).sum();"
    nodes = repo / "rattle/tests/programs/vec/app/proofs/Nodes.antt"
    proof_no, proof = next((k + 1, s) for k, s in enumerate(nodes.read_text().split("\n")) if s.strip().startswith("at-requires"))
    assert proof.strip() == ("at-requires = λ known. subst (λ n. known.loop-index.index < n) "
                             "known.len.ensures.value known.loop-index-test.is;")

    # ---- zlib: one contract, three bodies -------------------------------------- #
    z = repo / "rattle/examples/zlib"
    variants = []
    for folder, what in (("lean_zip", "lean-zip's algorithm"), ("faster", "a faster algorithm"), ("assembly", "the faster algorithm, with AVX-512 assembly")):
        path = z / "variants" / folder / "src/lib.rt"
        no, fn = block(path, r"pub fn deflate\(", r"^\}$")
        variants.append({"folder": folder, "what": what, "path": f"rattle/examples/zlib/variants/{folder}/src/lib.rt",
                         "line": no, "lines": fn, "doc": next(s[4:] for s in path.read_text().split("\n") if s.startswith("//! "))})
    assert len({tuple(v["lines"][:4]) for v in variants}) == 1, "the signature and the contract are the same three times"
    assert len({v["lines"][4] for v in variants}) == 3, "and the three bodies differ"
    assert all(len(v["lines"]) == 6 for v in variants)

    # the contract a person reads: compress, in zip/src/lib.rt; its body calls the chosen version's deflate
    zip_rt = z / "zip/src/lib.rt"
    zip_lines = zip_rt.read_text().split("\n")
    c_no, compress = block(zip_rt, r"pub fn compress\(", r"ensures decodes")
    assert len(compress) == 3 and compress[2].strip() == "ensures decodes { twin.decode (take result out.new) ≡ Some data.now }"
    assert "use codec::{deflate, inflate};" in zip_lines and "ghost { use Rattle.format.specs.Zlib as twin };" in zip_lines
    call_no = next(k + 1 for k, t in enumerate(zip_lines) if t.strip() == "let len = deflate(data, level, body);")
    assert 'actual = select({' in (z / "BUILD.bazel").read_text() and 'name = "codec"' in (z / "BUILD.bazel").read_text()

    # speeds, as multiples of libdeflate's: the "Held out" row of the benchmark's table
    bench = (z / "benchmark/README.md").read_text()
    header = next(s for s in bench.split("\n") if s.startswith("| | Level 6, over `lean-zip-pgo`"))
    cols = [c.strip() for c in header.strip("|").split("|")]
    row = next(s for s in bench.split("\n") if s.startswith("| Held out |"))
    cells = [c.strip() for c in row.strip("|").split("|")]
    triple = lambda name: [float(x) for x in cells[cols.index(name)].split(",")]  # noqa: E731
    ratios = {"compress6": triple("Level 6, over libdeflate"), "decode": triple("Decoding, over libdeflate")}
    cells = [c.strip() for c in next(t for t in bench.split("\n") if t.startswith("| Intel: held out |")).strip("|").split("|")]
    ratios_intel = {"compress6": triple("Level 6, over libdeflate"), "decode": triple("Decoding, over libdeflate")}
    has(z / "benchmark/README.md", "We tuned our codec on an AMD Zen 5 processor, and on a mix of files like the held-out one.")
    has(z / "benchmark/README.md", "Each cell has the speed of `rattle-lean-zip`, `rattle-faster` and `rattle-assembly`, as a multiple of the other codec's at the same level.")
    has(z / "benchmark/README.md", "On fresh 4 KiB pieces, every codec but lean-zip is faster than all of ours.")
    has(z / "benchmark/README.md", "libdeflate 1.26")

    # the repository's own plot of decoding speed (MiB/s, raw format), for the README
    svg = (z / "plots/decompression.svg").read_text()
    plot = [{"codec": m.group(1), "mib_s": int(m.group(2))} for m in re.finditer(
        r'text-anchor="end" fill="[^"]+">([^<]+)</text>\s*<text[^>]*>(\d+) \(', svg)]
    assert len(plot) == 11 and plot[0] == {"codec": "rattle-assembly", "mib_s": 1880}

    # what a person reads, and what is left to the checker
    # (eight of its source files are links into third_party/, where ported code is kept
    # with its licence: they are part of the example, and are counted with it)
    zfiles = tracked(repo, "rattle/examples/zlib", links=True)
    zcount, zlinked = Counter(), 0
    for name in zfiles:
        zcount[kind(name)] += n_lines(repo / name)
        zlinked += (repo / name).is_symlink()
    assert zlinked == 8 and zcount["lemmas"] == 0 and zcount["antt_other"] == 0
    read = {"zip/src/lib.rt": n_lines(z / "zip/src/lib.rt"),
            "format/src": sum(n_lines(repo / n) for n in zfiles if n.startswith("rattle/examples/zlib/format/src/"))}
    has(z / "README.md", "To believe the theorem, a reader needs to read [`zip/src/lib.rt`](zip/src/lib.rt) and the reference decoder in [`format/src`](format/src/lib.rt).")
    # ... and, for the two command-line programs, a little more
    has(z / "README.md", "For the programs, they also need each `main`, [`compress/specs`](compress/specs/Lib.antt), [`Filter.antt`](cli/specs/Filter.antt) and the standard library's [`Io.antt`](../../library/std/specs/System/Io.antt).")
    more = [z / "compress/src/main.rt", z / "decompress/src/main.rt", z / "cli/specs/Filter.antt",
            repo / "rattle/library/std/specs/System/Io.antt", *sorted((z / "compress/specs").glob("*.antt"))]
    read_programs = sum(n_lines(f) for f in more)
    has(z / "README.md", "which is about 500 lines of ordinary Rattle code that follows the RFCs")
    has(z / "README.md", "A caller only sees these contracts, so swapping implementations is a choice in [`BUILD.bazel`](BUILD.bazel), and no proof above them changes.")
    has(z / "README.md", "Importantly, the inline x86 assembly is *still verified against the specification*!")

    # ---- sentences the film quotes or leans on ---------------------------------- #
    readme, threat = repo / "README.md", repo / "rattle/docs/THREAT_MODEL.md"
    details, guide = repo / "rattle/docs/THREAT_MODEL_DETAILS.md", repo / "rattle/docs/GUIDE.md"
    quotes = {
        "llms": has(readme, "We believe formal verification of programs is a critical technology for enabling the correct and secure development of software when LLMs write most code."),
        "preview": has(readme, "Research preview. Not maintained and not accepting contributions."),
        "audit": has(readme, "Rattle is not security audited, so it should not be used for deployment or verification of untrusted or malicious code."),
        "production": has(readme, "AnTT and Rattle both have known holes, and there may be more. Please do not use either for production use cases."),
        "no_check": has(readme, "has no bounds check, since each caller proves that the index is in bounds."),
        "models": has(readme, "Our design of Rattle is intended to scale to large codebases and with increasing model intelligence, where smarter models can assist with mechanizing the proofs for increasingly complex implementations."),
        "backend": has(readme, "The compiler then lowers MIR into an x86 Linux executable via its verified backends, and each backend has to prove that it preserves the original program's semantics."),
        "frontend": has(readme, "Because the surface language does not currently have defined semantics, the frontend's compilation of Rattle source to MIR is trusted."),
        "model": has(readme, "Our proofs end at a model of x86 and Linux, whose match with the real ones is tested, not proved."),
        "zlib": has(readme, "that decompresses whole files about 1.5x as fast as libdeflate, the fastest unverified library in our preliminary benchmark."),
        "linux": has(readme, "from reset to a shell on four processors"),
        "author": has(threat, "Given a correct trusted base, Rattle is designed so that you can trust a program without reading its proofs, even if their author is careless or looking for a shortcut."),
        "review": has(threat, "You still need to review the contracts and specifications, including any `lemmas/` that they import."),
        "kernel": has(threat, "Its kernel and elaborator are new, and no person has read the kernel line by line."),
        "misleading": has(threat, "A contract can say less than it appears to, without any warning."),
        "front_end": has(threat, "Proofs are about MIR, so a bug in lowering source to MIR or in reading a contract means that we verify the wrong program or statement."),
        "machine": has(threat, "We trust our models of x86 and Linux, whose Lean version is tested (often on an emulated processor) but not proven to match real systems."),
        "agents_kernel": has(details, "AnTT reports that AI agents wrote it in December 2026"),
        "audit_bugs": has(details, "They did find about 40 bugs in the front end"),
        "build_fails": has(guide, "the build fails unless every proof checks, apart from any modules that its Bazel file lists as unproved."),
        "unproved": has(guide, "`rattle build --unproved` also skips proofs"),
        "hostile": has(threat, "We don't defend against hostile source code, dependencies or build files, or against an attacker on the build machine."),
        "every_run": has(threat, "Assuming that the trusted base is correct, every run of a verified executable:"),
        "meets_main": has(threat, "Meets `main`'s contract, including never panicking if the contract says so."),
        "abort": has(threat, "A verified program can still abort by running out of a resource, such as stack, heap or threads"),
        "binary": has(threat, "The backend's source is verified, but the executable that you run is not"),
        "front_bugs": has(threat, "The front end's correctness is best effort"),
        "miscompiles": has(threat, "silently miscompiles some programs"),
        "killed": has(repo / "rattle/compiler/backend/refinement/README.md", "Every fair run of the executable corresponds to a fair run of its MIR, unless the process is killed."),
        "holes": has(readme, "AnTT and Rattle both have known holes, and there may be more."),
        "lean_twin": has(threat, "We test its Lean version and assume that the AnTT version is equivalent."),
        "caller": has(guide, "Each verified caller must prove `P`. Nothing checks it at run time."),
        "agentic": has(repo / "antt/README.md", "AnTT is designed for large-scale verification projects consisting primarily of agent-authored code."),
        "hardware": has(repo / "x86-model/README.md", "as well as large amounts of fuzz testing on real hardware"),
        "linux_row": has(repo / "x86-model/x86-examples/README.md", "| `linux` | Linux 7.0 boots from reset on four processors, to a shell | 52 million | 9 |"),
        "elf": has(repo / "rattle/examples/exprc/README.md", "which covers loading the ELF file, decoding and executing instructions, and servicing system calls"),
    }
    # the goals of the caller's function, as its proof names them (scene 5 shows three)
    main_no, main_fn = block(app, r"^fn main\(\) -> u8", r"ensures")
    assert [t.strip() for t in main_fn] == ["fn main() -> u8", "ensures { result ≡ 33 }"]
    goals = re.findall(r"^  ([a-z_\-]+) = λ known", nodes.read_text().split("pub impl-Node-sum {𝓁}")[1], re.M)
    assert goals[:4] == ["loop-index-init", "at-requires", "sum-requires", "sum-smaller"], goals

    facts = {
        "repo": {"url": "https://github.com/anthropics/rattle", "commit": head[0], "date": head[1], "subject": head[2],
                 "files": len(everything), "links_skipped": links, "lines": total},
        "lines": {**{k: by_kind[k] for k in ("rattle", "proofs", "specs", "lemmas", "antt_other", "rust", "lean")},
                  "in_rattle_folder": {k: rattle_by_kind[k] for k in ("rattle", "proofs", "specs", "lemmas", "antt_other")}},
        "at": {"path": "rattle/tests/programs/vec/vec/src/lib.rt", "line": at_line, "lines": at},
        "len": {"line": len_line, "lines": length},
        "caller": {"path": "rattle/tests/programs/vec/app/src/main.rt", "line": loop_line, "lines": loop,
                   "main": {"line": main_no, "lines": main_fn}},
        "proof": {"path": "rattle/tests/programs/vec/app/proofs/Nodes.antt", "line": proof_no, "text": proof.strip(), "goals": goals},
        "zlib": {"variants": variants, "ratios": ratios, "ratios_intel": ratios_intel, "plot": plot, "read": read,
                 "read_programs": read_programs,
                 "compress": {"path": "rattle/examples/zlib/zip/src/lib.rt", "line": c_no, "lines": compress, "call_line": call_no},
                 "lines": {k: zcount[k] for k in ("rattle", "proofs", "specs")}, "linked_files": zlinked},
        "quotes": quotes,
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False) + "\n")

    z_lines = facts["zlib"]["lines"]
    print(f"{len(everything):,} files ({links:,} links skipped), {total:,} lines at {head[0][:9]} ({head[1]})")
    print("lines:", {k: f"{v:,}" for k, v in facts["lines"].items() if isinstance(v, int)})
    print("in rattle/:", {k: f"{v:,}" for k, v in facts["lines"]["in_rattle_folder"].items()})
    print("zlib folder:", z_lines, "sum", sum(z_lines.values()), "| to read:", read, sum(read.values()))
    print("ratios over libdeflate:", ratios, "| on Intel:", ratios_intel, "| more to read for the programs:", read_programs)
    print("goals of Node::sum:", goals)
    print("facts.json written")


if __name__ == "__main__":
    main()
