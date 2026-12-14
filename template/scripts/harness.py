"""Check the project's design, board and result history without mutating Git."""
import argparse
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import re
import sys

if sys.version_info < (3, 13):
    sys.exit("GameDevHarness requires Python 3.13 or newer. Run this command with python3.13.")

# Keep read-only checks from leaving untracked files in the game checkout.
sys.dont_write_bytecode = True
import spec
import sync_agents

ROOT = Path(__file__).resolve().parents[1]
FEATURE = r"F-[0-9]{3,}[a-z]*(?:-[a-z0-9]+)*"
HASH = r"[0-9a-f]{7,64}"


@dataclass
class Item:
    name: str
    milestone: str
    deps: set
    systems: set
    flags: set
    state: str
    commit: str
    stage: str = ""
    failures: str = ""
    correction: str = ""

    @property
    def gate(self):
        return self.name.endswith("-GATE")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(cell):
    if cell == "-":
        return set()
    tokens = [token.strip() for token in cell.split(",")]
    require(all(tokens) and len(tokens) == len(set(tokens)), f"invalid list {cell!r}")
    return set(tokens)


def read_plan(root):
    lines = [line for _, line in spec._prose(root / "IMPLEMENTATION_PLAN.md")]
    require(lines.count("## Board") == 1, "need exactly one ## Board at end of plan")
    start = lines.index("## Board")
    cards = [line.split()[1] for line in lines[:start] if line.startswith("### F-")]
    header = "| Item | Milestone | Dependencies | Systems | Flags | State | Commit |"
    require(lines[start+1:start+3] == [header, "|---|---|---|---|---|---|---|"],
            "restore the seven-column board header and separator")
    items = {}
    milestone = 0
    count = 0
    for line in lines[start+3:]:
        cols = [col.strip() for col in line.strip("|").split("|")]
        require(line.startswith("|") and line.endswith("|") and len(cols) == 7, f"bad row {line}")
        name, m, deps, systems, flags, state, commit = cols
        require(m == f"M{milestone}" and name not in items, f"{name}: wrong milestone or duplicate")
        item = Item(name, m, fields(deps), fields(systems), fields(flags), state, commit)
        if item.gate:
            require(name == m + "-GATE" and count and not (item.deps or item.systems or item.flags),
                    f"{name}: gates close a nonempty milestone, use - for dependencies, systems and flags")
            milestone += 1
            count = 0
        else:
            require(re.fullmatch(FEATURE, name) and cards.count(name) == 1, f"{name}: need one card")
            require(item.systems and item.flags <= {"P", "no-brief", "gate-fix", "asset", "narrative"}
                    and not {"asset", "narrative"} <= item.flags, f"{name}: check systems or flags")
            count += 1
        require(state in {"open", "active", "blocked", "stopped", "done"}, f"{name}: bad state")
        require(re.fullmatch(HASH, commit) if state == "done" else commit == "-",
                f"{name}: only done rows carry a commit")
        items[name] = item
    require(count == 0, "missing closing milestone gate")
    require(len(set(cards)) == len(cards), "duplicate card heading")
    # A stopped record must not disappear just because both its row and heading were lost.
    for record in (root / "docs/features").glob("*.md"):
        if re.fullmatch(FEATURE, record.stem):
            require(record.stem in cards, f"{record.name}: missing feature heading")
        elif re.fullmatch(r"M[0-9]+-GATE", record.stem):
            require(record.stem in items, f"{record.name}: missing milestone gate")
    for name in set(cards) - items.keys():
        require(re.fullmatch(FEATURE, name), f"bad feature heading {name}")
        list(successors(root, name, items, set(), set(cards)))
    return items


def results(path):
    if not path.exists():
        return []
    return [line for _, line in spec._prose(path) if line.startswith("RESULT ")]


def history(item, records):
    """Replay exit artifacts in file order. A verdict binds to the tested code revision."""
    stage = "GATE" if item.gate else ("BUILD" if "no-brief" in item.flags else "BRIEF")
    counts = {"GATE": 0} if item.gate else {"REVIEW": 0, "PLAYTEST": 0}
    candidate = ""
    merged = ""
    for line in records:
        error = f"{item.name}: expected {stage}, got {line!r}"
        if stage == "BRIEF" and line == "RESULT BRIEF READY":
            stage = "BUILD"
            continue
        if stage == "DONE" and not item.gate and re.fullmatch("RESULT REVERT " + HASH, line):
            stage, merged = "FIX", ""
            continue
        # A tooling fix may interrupt review or playtest. Invalidate earlier approvals.
        fix = stage in {"FIX", "REVIEW", "PLAYTEST", "MERGE"} and line.startswith("RESULT FIX ")
        if stage == "BUILD" or fix:
            action = "FIX" if fix else "BUILD"
            match = re.fullmatch(f"RESULT {action} GREEN ({HASH})", line)
            require(match, error)
            candidate, stage = match[1], "REVIEW"
            continue
        if stage == "MERGE":
            match = re.fullmatch("RESULT MERGE (" + HASH + ")", line)
            require(match, error)
            merged, stage = match[1], "DONE"
            continue
        require(stage in counts, error)
        match = re.fullmatch(f"RESULT {stage} (PASS|FAIL) ({HASH})(?: ({FEATURE}))?", line)
        require(match and (item.gate or match[2] == candidate), error)
        verdict, rev, correction = match.groups()
        if item.gate:
            require(rev != candidate, f"{item.name}: gate retry needs the corrected main revision")
            candidate = rev
        if stage == "GATE" and verdict == "FAIL" and not counts[stage]:
            require(correction, f"{item.name}: name the gate fix card after the first FAIL")
            item.correction = correction
        else:
            require(not correction, error)
        counts[stage] = counts[stage] + 1 if verdict == "FAIL" else 0
        if counts[stage] >= 2:
            stage = "STOPPED"
        elif verdict == "FAIL":
            stage = "GATE" if item.gate else "FIX"
        elif item.gate:
            merged, stage = rev, "DONE"
        else:
            stage = {"REVIEW": "PLAYTEST", "PLAYTEST": "MERGE"}[stage]
    item.stage = stage
    item.failures = ", ".join(f"{k}={v}" for k, v in counts.items())
    require((item.state == "done") == (stage == "DONE") and (not merged or merged == item.commit),
            f"{item.name}: board and recorded completion disagree")
    require((item.state == "stopped") == (stage == "STOPPED"),
            f"{item.name}: reconcile stop state before continuing ({item.failures})")
    require(item.gate or item.state != "open" or not records, f"{item.name}: history requires a reservation")


def successors(root, name, items, seen, cards=None):
    """Every off-board card must lead to real work via archived split records."""
    require(name not in seen, f"{name}: cyclic or duplicate successor")
    require(cards is None or name in cards, f"{name}: missing card heading")
    seen.add(name)
    if name in items:
        yield items[name]
        return
    records = results(root / "docs/features" / (name + ".md"))
    require(records and records[-1].startswith("RESULT SPLIT "), f"{name}: need a board row or an archived split")
    children = records[-1].split()[2:]
    require(len(children) >= 2 and all(re.fullmatch(FEATURE, c) for c in children),
            f"{name}: list all successor IDs on the RESULT SPLIT line")
    for child in children:
        yield from successors(root, child, items, seen, cards)


def check(root, items):
    previous = None
    current = set()
    pending = set(items)
    corrections = set()
    for item in items.values():
        item.deps = {d + "-GATE" if re.fullmatch(r"M\d+", d) else d for d in item.deps}
        if previous:
            item.deps.add(previous)
        if item.gate:
            item.deps.update(current)
            previous, current = item.name, set()
        else:
            current.add(item.name)
        require(item.deps <= items.keys(), f"{item.name}: unknown dependency")
        if item.state != "open":
            require(all(items[d].state == "done" for d in item.deps),
                    f"{item.name}: prerequisites incomplete")
        path = root / "docs/features" / (item.name + ".md")
        history(item, results(path))
        if item.correction:
            for fix in successors(root, item.correction, items, set()):
                corrections.add(fix.name)
                require("gate-fix" in fix.flags and fix.name in item.deps
                        and fix.milestone == item.milestone,
                        f"{item.name}: missing gate-fix card {fix.name} in this milestone")
    unmatched = {i.name for i in items.values() if "gate-fix" in i.flags} - corrections
    require(not unmatched, "gate-fix without a failed gate: " + ", ".join(sorted(unmatched)))
    while pending:
        ready = {key for key in pending if not items[key].deps & pending}
        require(ready, "dependency cycle involving " + ", ".join(sorted(pending)))
        pending -= ready
    active = [i for i in items.values() if i.state in {"active", "blocked"}]
    require(len(active) <= 3, "at most three simultaneous cards")
    for a, b in combinations(active, 2):
        require("P" in a.flags & b.flags and not a.systems & b.systems,
                f"{a.name} and {b.name}: require P and disjoint systems")


def owner(item):
    """Name the flag that hands BUILD and FIX to a specialist other than the developer."""
    return next((flag for flag in ("asset", "narrative") if flag in item.flags), "")


def next_action(items):
    for state in ("stopped", "blocked", "active"):
        matches = [f"{i.name} ({i.stage}, {i.failures}{', ' + owner(i) if owner(i) else ''})"
                   for i in items.values() if i.state == state]
        if matches:
            return ("RESUME" if state == "active" else state.upper()) + " " + ", ".join(matches)
    for i in items.values():
        if i.state == "open" and all(items[d].state == "done" for d in i.deps):
            if i.gate:
                return "GATE DUE " + i.name
            return "NEXT " + i.name + (f" ({owner(i)})" if owner(i) else "")
    return "COMPLETE" if items else "SETUP REQUIRED — no cards"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "index", "next"])
    action = parser.parse_args().action
    index = spec.validate(ROOT, write=action == "index")
    print("Open GDD edits:", ", ".join(index["gdd_edit_requests_open"]) or "none")
    if action == "index":
        print("Updated data/spec_index.json. Run check to verify the board.")
        return
    sync_agents.sync(ROOT)
    items = read_plan(ROOT)
    check(ROOT, items)
    if action == "check":
        print("Structure OK | {} board rows | Game tests are separate.".format(len(items)))
    print(next_action(items))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as problem:
        sys.exit(f"Harness error: {problem}")
