"""record.py: everything the film shows or says, read from the recorded runs.

Three runs of the factory (``data/factory/factory.mjs``) are kept in ``data/run/``:

* ``parallel``: the twenty tickets handed out at once (the wall, the trains);
* ``serial``:   the same factory with one ticket in flight at a time (one station
  alone, and the baseline the parallel run is compared with);
* ``extra``:    two more tickets on the final main of ``parallel``: one that no check
  describes, one that the checks contradict.

Nothing here is typed in: times, costs, traces, patches and quotations come from
``events.jsonl`` / ``run.json`` / ``patches.json``. The sentences of the narration that
state a number are asserted at the bottom of this file.

    python3 record.py        # prints the facts
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "data" / "run"
SHOP = HERE / "data" / "shop"  # the shop as the factory received it, with its checks
AREAS = ("catalog", "plant", "cart", "checkout", "shell")
AREA_NAMES = {"catalog": "catalogue", "plant": "plant page", "cart": "cart", "checkout": "checkout", "shell": "shell"}


def suite():
    """The checks in the order the runner reports them: ``[(id, title, area), ...]``."""
    out = []
    for area in AREAS:
        src = (SHOP / "checks" / "scenarios" / f"{area}.mjs").read_text()
        for m in re.finditer(r'check\("([a-z-]+)",\s*(["\'])(.*?)\2,\s*async', src):
            out.append((m.group(1), m.group(3), area))
    return out


SUITE = suite()
CHECK_IDS = [c[0] for c in SUITE]


@dataclass
class Tool:
    t0: float
    t1: float
    name: str
    input: dict
    ok: bool
    out: str
    attempt: int

    @property
    def kind(self):
        """What the strip shows: a check run, a look at the code, or an edit."""
        if self.name == "Bash":
            return "check"
        return "edit" if self.name == "Edit" else "read"

    @property
    def passed(self):
        """For a check run: did every check in it pass?"""
        return self.name == "Bash" and "✗" not in self.out and " 0 failed" in self.out

    @property
    def what(self):
        if self.name == "Bash":
            return self.input.get("command", "")
        return self.input.get("file_path") or self.input.get("pattern") or ""


@dataclass
class Station:
    n: int
    dispatch: float = 0.0
    turns: list = field(default_factory=list)  # agent_done rows, with t0
    tools: list = field(default_factory=list)
    says: list = field(default_factory=list)  # (t, text, attempt)
    gates: list = field(default_factory=list)  # (t0, t1, row)
    commits: list = field(default_factory=list)  # (t, hash)
    queued: list = field(default_factory=list)
    merged: dict | None = None
    conflict: dict | None = None
    resolved: dict | None = None
    refused: dict | None = None
    gave_up: dict | None = None
    no_change: list = field(default_factory=list)

    @property
    def done(self):
        """When its first turn ended (the station thinks the ticket is done)."""
        return self.turns[0]["t"]

    @property
    def fixed(self):
        """When its own check first passed."""
        hits = [t.t1 for t in self.tools if t.kind == "check" and t.passed]
        return hits[0] if hits else self.done

    @property
    def cost(self):
        return sum(t["cost"] for t in self.turns)

    @property
    def model_seconds(self):
        return sum(t["api_seconds"] for t in self.turns)


class Run:
    def __init__(self, name):
        d = RUNS / name
        self.name = name
        self.info = json.loads((d / "run.json").read_text())
        self.events = [json.loads(line) for line in (d / "events.jsonl").read_text().splitlines()]
        self.patches = json.loads((d / "patches.json").read_text())
        self.tickets = {t["n"]: t for t in json.loads((d / "tickets.json").read_text())}
        self.wall = self.info["wall_seconds"]
        self.stations = {n: Station(n) for n in self.tickets}
        self.trains = {}  # number -> {"t0", "t1", "cars", "refused", "gate"}
        open_tools, open_turns, open_gates = {}, {}, {}
        for e in self.events:
            ev, n = e["ev"], e.get("ticket")
            s = self.stations.get(n)
            if ev == "dispatch":
                s.dispatch = e["t"]
            elif ev == "agent_start":
                open_turns[(n, e["attempt"])] = e["t"]
            elif ev == "agent_done":
                s.turns.append({**e, "t0": open_turns.get((n, e["attempt"]), s.dispatch)})
            elif ev == "tool":
                open_tools[e["id"]] = e
            elif ev == "tool_done":
                a = open_tools.pop(e["id"])
                s.tools.append(Tool(a["t"], e["t"], a["name"], a["input"], e["ok"], e["out"], a["attempt"]))
            elif ev == "say":
                s.says.append((e["t"], e["text"], e["attempt"]))
            elif ev == "gate_start":
                open_gates[n if n is not None else ("train", e["train"], e["where"])] = e["t"]
            elif ev == "gate":
                if n is not None:
                    s.gates.append((open_gates.pop(n), e["t"], e))
                else:
                    t0 = open_gates.pop(("train", e["train"], e["where"]))
                    self.trains[e["train"]].setdefault("gates", []).append((t0, e["t"], e))
            elif ev == "commit":
                s.commits.append((e["t"], e["commit"]))
            elif ev == "queued":
                s.queued.append(e["t"])
            elif ev == "merged":
                s.merged = e
            elif ev == "conflict":
                s.conflict = e
            elif ev == "resolved":
                s.resolved = e
            elif ev == "refused":
                s.refused = e
                self.trains[e["train"]]["refused"].append(n)
            elif ev == "gave_up":
                s.gave_up = e
            elif ev == "no_change":
                s.no_change.append(e)
            elif ev == "train_start":
                self.trains[e["train"]] = {"t0": e["t"], "cars": [], "refused": [], "gates": [], "asked": e["cars"]}
            elif ev == "coupled":
                self.trains[e["train"]]["cars"].append(n)
            elif ev == "train_done":
                self.trains[e["train"]]["t1"] = e["t"]
        for s in self.stations.values():
            s.tools.sort(key=lambda t: t.t0)

    def patch(self, n, which=0):
        """The diff of the ``which``-th commit of station ``n`` (0: its own first commit)."""
        return self.patches[self.stations[n].commits[which][1]]

    def changed_lines(self, patch):
        """``(removed, added)``: the lines of a patch, without their leading sign."""
        body = [ln for ln in patch.splitlines() if not ln.startswith(("---", "+++", "diff ", "index ", "@@"))]
        return ([ln[1:] for ln in body if ln.startswith("-")], [ln[1:] for ln in body if ln.startswith("+")])


PAR, SER, EXT = Run("parallel"), Run("serial"), Run("extra")
TICKETS = PAR.tickets
N = len(TICKETS)
TICKET_OF_CHECK = {t["check"]: n for n, t in TICKETS.items()}
SHOTS = json.loads((HERE / "data" / "shots.json").read_text()) if (HERE / "data" / "shots.json").exists() else None


def mmss(seconds):
    """168.9 -> '2:49'."""
    s = round(seconds)
    return f"{s // 60}:{s % 60:02d}"


# ---- the facts the narration states, asserted --------------------------------------------- #
P, S, X = PAR.info, SER.info, EXT.info
assert P["model"] == S["model"] == X["model"] == "claude-haiku-5-5"
assert P["started_at"].startswith("2026-12-12") and S["started_at"].startswith("2026-12-12")
assert len(SUITE) == P["checks"] == 40 and P["passing_before"] == 20 and P["passing_after"] == 40  # "forty checks. Twenty pass."
assert sorted(TICKET_OF_CHECK) == sorted(set(CHECK_IDS) - {c for c in CHECK_IDS if c not in TICKET_OF_CHECK})
assert N == 20 and P["merged"] == S["merged"] == 20 and not P["gave_up"] and not S["gave_up"]
assert S["passing_after"] == 40 and not P["errors"] and not S["errors"] and not X["errors"]

# one station, alone (the first ticket of the serial run)
ONE = SER.stations[1]
assert ONE.merged["order"] == 1 and abs(ONE.merged["t"] - 9.4) < 0.05  # "nine point four seconds"
assert 0.0020 < ONE.cost < 0.0030  # "a quarter of a cent"
assert [t.name for t in ONE.tools].count("Read") == 3  # "it reads three files"
ONE_CHECKS = [t for t in ONE.tools if t.kind == "check"]
assert len(ONE_CHECKS) == 2 and not ONE_CHECKS[0].passed and ONE_CHECKS[1].passed  # red, then green
assert 'expected #cart-count to read "1", got "0"' in ONE_CHECKS[0].out
assert mmss(SER.wall) == "2:49"  # "two minutes and forty-nine seconds"

# twenty at once
FIRST_DONE = min(s.done for s in PAR.stations.values())
LAST_DONE = max(s.done for s in PAR.stations.values())
assert round(FIRST_DONE) == 12 and round(LAST_DONE) == 33  # "at twelve seconds ... at thirty-three"
assert 47 <= PAR.wall < 47.5  # "by forty-seven seconds"
assert 0.03 < P["cost_usd"] < 0.04  # "under four cents"
SPEEDUP = SER.wall / PAR.wall
assert 3.4 < SPEEDUP < 3.7  # "three and a half times faster"
ALONE = sum(s.turns[0]["seconds"] for s in SER.stations.values()) / N  # seconds a station takes alone
CROWD = sum(s.turns[0]["seconds"] for s in PAR.stations.values()) / N  # and with nineteen others
assert 6.5 < ALONE < 7.5 and 22 < CROWD < 24  # "seven seconds alone, twenty-three in the crowd"
# of which the model itself (the time the sessions spent waiting for its answers): hardly more
MODEL_ALONE = sum(s.turns[0]["api_seconds"] for s in SER.stations.values()) / N
MODEL_CROWD = sum(s.turns[0]["api_seconds"] for s in PAR.stations.values()) / N
assert 4.5 < MODEL_ALONE < 4.8 and 5.0 < MODEL_CROWD < 5.4  # "4.7 s" and "5.2 s"
# what the clocks leave out: starting the sessions and their copies of the code, before the tickets
WARMUP = {"serial": S["warmup_seconds"], "parallel": P["warmup_seconds"]}
assert WARMUP == {"serial": 30.4, "parallel": 42.5}
END_TO_END = (SER.wall + WARMUP["serial"]) / (PAR.wall + WARMUP["parallel"])
assert 2.1 < END_TO_END < 2.3  # with the warm-up counted: 2.2 times, not 3.6

# the gate
STATION_GATES = [g for s in PAR.stations.values() for g in s.gates]
assert all(g[2]["ok"] for g in STATION_GATES) and P["gate_rejections"] == 0
assert all(s.gates[0][2]["ok"] and s.turns[0]["attempt"] == 1 for s in PAR.stations.values())  # "at the first try"
assert not any(e["ev"] == "checks_restored" for e in PAR.events)  # no station touched the checks
# "in the factory's browser, from the factory's own copy of the scripts": every check run, a
# station's or the gate's, went to the factory's one browser (data/shop/checks/farm.mjs runs its
# own copy of the checks, whatever the station's copy of the shop contains)
assert P["check_farm"] == S["check_farm"] == "one headless Chrome, 12 pages"
assert "The checks are the farm's own" in (SHOP / "checks" / "farm.mjs").read_text()

# merge trains
assert P["trains"] == len(PAR.trains) == 6
BIG = PAR.trains[4]
assert len(BIG["cars"]) == 12 and BIG["gates"][0][2]["total"] == 35  # "twelve changes ... thirty-five checks"
assert 1.25 <= BIG["gates"][0][2]["seconds"] < 1.35  # "one point three seconds"
assert P["conflicts"] == 1 and PAR.trains[5]["refused"] == [2]  # "on the fifth train, ticket two did not fit"
assert PAR.stations[16].merged["train"] == 4 and PAR.stations[2].merged["train"] == 6  # sixteen was on main; two took the next
RESOLVE = [t for t in PAR.stations[2].turns if t["kind"] == "resolve"][0]
assert RESOLVE["seconds"] < 5  # "in under five seconds"
assert PAR.stations[2].merged["order"] == 20 and PAR.stations[2].merged["passing"] == 40

# ticket 18: a fix that does what its check asks, and what it still lets through
_c18 = PAR.patch(18)
FIX18 = tuple(lines[0].strip() for lines in PAR.changed_lines(_c18))
assert FIX18 == ('return value.includes(".");', 'return value.includes("@") && value.includes(".");')
assert "src/checkout.js" in _c18 and PAR.stations[18].merged["train"] == 4


def passes18(address):
    """The merged fix, read as it is written: an "@" and a "." somewhere in the address."""
    return "@" in address and "." in address


assert not passes18("anna.example.com") and passes18("@.")  # the check's address is refused; "@." is not
_src18 = (SHOP / "checks" / "scenarios" / "checkout.mjs").read_text()
CHECK18 = [ln.strip() for ln in re.search(r'check\("email-check".*?\{\n(.*?)\n  \}\),', _src18, re.S).group(1).splitlines()]
assert CHECK18[1:] == ['await page.type("#email", "anna.example.com");', 'await page.press("Tab");',
                       'await page.expectVisible("#email-error");']
assert SHOTS is None or SHOTS["tickets"]["18"]["atdot"] == {"typed": "@.", "error_shown": False}  # the picture of it

# what the checks cannot see
POP, COMMA = EXT.stations[21], EXT.stations[22]
assert POP.merged and POP.gates[0][2]["passed"] == 40 and "the visual result is unverified" in POP.turns[0]["text"]
assert "darker green fill, heavier text and an orange glow" in POP.turns[0]["text"]
assert COMMA.gave_up and not COMMA.commits and len(COMMA.no_change) == 3
COMMA_RUN = [t for t in COMMA.tools if t.kind == "check" and "✗" in t.out][0]
COMMA_FAILS = re.findall(r"✗ ([a-z-]+)\n\s+(.*)", COMMA_RUN.out)
assert len(COMMA_FAILS) == 5 and "35 passed, 5 failed" in COMMA_RUN.out  # "five checks failed"
assert "someone needs to decide that the comma supersedes those five checks" in COMMA.turns[0]["text"]
for _, _err in COMMA_FAILS:  # "because they expect a point": each expected "€x.yy" and got "€x,yy"
    _exp, _got = re.match(r'expected .*? to (?:read|list) (.*), got (.*)$', _err).groups()
    assert "." in _exp and "," not in _exp.replace('","', "") and _got == _exp.replace(".", ","), _err
COMMA_EDITS = [t.input for t in COMMA.tools if t.name == "Edit"]  # "it took its change back"
assert len(COMMA_EDITS) == 2 and COMMA_EDITS[0]["file_path"] == COMMA_EDITS[1]["file_path"] == "src/format.js"
assert COMMA_EDITS[1]["new_string"] == COMMA_EDITS[0]["old_string"] and COMMA_EDITS[1]["old_string"] == COMMA_EDITS[0]["new_string"]
assert POP.merged["passing"] == 40 and [t.name for t in POP.tools].count("Edit") == 1
assert len(COMMA.no_change) == 3  # the factory asked twice more; the station answered the same


if __name__ == "__main__":
    print(f"suite: {len(SUITE)} checks; tickets: {N}")
    print(f"serial   {SER.wall:6.1f} s ({mmss(SER.wall)})  cost ${S['cost_usd']}  station alone {ALONE:.1f} s")
    print(f"parallel {PAR.wall:6.1f} s  cost ${P['cost_usd']}  station in the crowd {CROWD:.1f} s  "
          f"first done {FIRST_DONE:.1f}  last done {LAST_DONE:.1f}  speed-up {SPEEDUP:.2f}")
    for no, tr in PAR.trains.items():
        print(f"  train {no}: {tr['t0']:5.1f} -> {tr['t1']:5.1f}  cars {tr['cars']}  refused {tr['refused']}"
              f"  gate {[(g[2]['total'], g[2]['seconds']) for g in tr['gates']]}")
    print(f"ticket 1 alone: merged at {ONE.merged['t']} s, ${ONE.cost:.4f}, model {ONE.model_seconds:.1f} s")
    print("comma fails:", COMMA_FAILS)
