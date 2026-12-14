"""Build the design index from Markdown and validate tuning and story state citations."""
import json
import math
import re
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile


def _prose(path):
    """Ignore fenced examples so sample rulings never become design authority."""
    fence = None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                fence = None
        elif re.match(r"```|~~~", line):
            fence = re.match(r"`+|~+", line)[0]
        elif line:
            yield n, line
    if fence:
        raise ValueError(f"{path.name}: unclosed code fence")


def _version(value):
    return tuple(map(int, value.split(".")))


def _gdd(path):
    sections, version = [], None
    for n, line in _prose(path):
        match = re.fullmatch(r"Version (\d+(?:\.\d+)*)(?: · .+)?", line)
        if match:
            if version is not None:
                raise ValueError(f"GDD.md:{n}: multiple Version lines")
            version = _version(match[1])
        heading = re.match(r"(?:## (\d+)\.|### (\d+\.\d+))\s+\S", line)
        if heading:
            key = "§" + (heading[1] or heading[2])
            if key in sections:
                raise ValueError(f"GDD.md:{n}: duplicate heading {key}")
            sections.append(key)
    if version is None or not sections:
        raise ValueError("GDD.md needs a Version line and numbered headings")
    return sections, version


HEADER = re.compile(
    r"(?P<id>R-\d{3,}) · (?P<day>\d{4}-\d{2}-\d{2}) · GDD (?P<refs>§[\d.]+(?: §[\d.]+)*)"
    r"(?P<request> · GDD-EDIT-NEEDED)?"
    r"(?: · RESOLVED in GDD v(?P<resolved>\d+(?:\.\d+)*))?"
    r"(?: · supersedes (?P<previous>R-\d{3,}))?"
    r"(?: · SUPERSEDED by (?P<next>R-\d{3,}))?"
    r" · Q:\s*\S.*"
)


def _headers(path):
    missing = []
    for n, line in _prose(path):
        if re.match(r"R-\d", line):
            if missing:
                raise ValueError(f"rulings.md:{n}: prior entry needs {missing[0]}")
            match = HEADER.fullmatch(line)
            if not match:
                raise ValueError(f"rulings.md:{n}: invalid ruling header or annotations")
            date.fromisoformat(match["day"])
            missing = ["Ruling:", "Why:"]
            yield match
        elif line.startswith(("Ruling:", "Why:")):
            if not missing or not line.startswith(missing[0]) or not line.split(":", 1)[1].strip():
                raise ValueError(f"rulings.md:{n}: unexpected or empty ruling field")
            missing.pop(0)
    if missing:
        raise ValueError(f"rulings.md: last entry needs {missing[0]}")


def _index(root):
    sections, version = _gdd(root / "GDD.md")
    ids, successors, predecessors = [], {}, {}
    pending, resolved, moot = [], {}, []
    for h in _headers(root / "docs/rulings.md"):
        key = h["id"]
        expected = f"R-{len(ids) + 1:03d}"
        if key != expected:
            raise ValueError(f"rulings.md: expected {expected}, found {key}")
        for ref in h["refs"].split():
            if ref not in sections:
                raise ValueError(f"{key}: unknown GDD section {ref}")
        if h["previous"]:
            if h["previous"] not in ids:
                raise ValueError(f"{key}: must supersede an earlier ruling")
            predecessors[key] = h["previous"]
        if h["next"]:
            successors[key] = h["next"]
        if h["resolved"]:
            if not h["request"] or h["next"] or _version(h["resolved"]) > version:
                raise ValueError(f"{key}: invalid GDD edit resolution")
            resolved[key] = h["resolved"]
        elif h["request"]:
            (moot if h["next"] else pending).append(key)
        ids.append(key)
    # Check both directions so two claims on one predecessor cannot silently collapse.
    for old, new in successors.items():
        if predecessors.get(new) != old:
            raise ValueError(f"{new} must supersede {old}")
    for new, old in predecessors.items():
        if successors.get(old) != new:
            raise ValueError(f"{old} must be marked SUPERSEDED by {new}")
    return {
        "gdd_sections": sections,
        "ruling_ids": ids,
        "superseded_ruling_ids": successors,
        "gdd_edit_requests_open": pending,
        "gdd_edit_requests_resolved": resolved,
        "gdd_edit_requests_moot": moot,
    }


def _json(path):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"{path.name}: duplicate key {key}")
            obj[key] = value
        return obj

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    except json.JSONDecodeError as error:
        raise ValueError(f"{path.name}: {error}") from error


def _source(name, key, source, index):
    """A registry entry must cite a numbered GDD section or a live ruling."""
    if not isinstance(source, str) or source not in index["gdd_sections"] + index["ruling_ids"]:
        raise ValueError(f"{name}: {key} has unknown source {source!r}")
    successors = index["superseded_ruling_ids"]
    if source in successors:
        live = source
        while live in successors:
            live = successors[live]
        raise ValueError(f"{name}: {key} cites superseded {source}, check {live}")


def _tuning(data, index):
    if not isinstance(data, dict):
        raise ValueError("tuning.json must map keys to entries")
    for key, entry in data.items():
        if not key.strip() or not isinstance(entry, dict) or set(entry) != {"value", "source"}:
            raise ValueError(f"tuning.json: {key!r} needs a key, value and source")
        value = entry["value"]
        if type(value) not in (bool, int, float) or (type(value) is float and not math.isfinite(value)):
            raise ValueError(f"tuning.json: {key} needs a finite number or boolean")
        _source("tuning.json", key, entry["source"], index)


STORY_TYPES = {"bool": bool, "int": int, "float": float, "string": str}


def _story_state(data, index):
    """Story variables shared by the dialogue and the game. An empty registry is valid."""
    if not isinstance(data, dict):
        raise ValueError("story_state.json must map variable names to entries")
    for key, entry in data.items():
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            raise ValueError(f"story_state.json: {key!r} is not a plain identifier")
        if not isinstance(entry, dict) or set(entry) != {"type", "default", "source"}:
            raise ValueError(f"story_state.json: {key} needs exactly type, default and source")
        kind, default = entry["type"], entry["default"]
        if not isinstance(kind, str) or kind not in STORY_TYPES:
            raise ValueError(f"story_state.json: {key} type must be one of " + ", ".join(STORY_TYPES))
        if type(default) is not STORY_TYPES[kind] or (kind == "float" and not math.isfinite(default)):
            raise ValueError(f"story_state.json: {key} default does not match type {kind}")
        _source("story_state.json", key, entry["source"], index)


def validate(root: Path, write=False):
    """Return the checked index. Regenerate only after all inputs validate."""
    path = root / "data/spec_index.json"
    try:
        index = _index(root)
        _tuning(_json(root / "data/tuning.json"), index)
        _story_state(_json(root / "data/story_state.json"), index)
        if write:
            if path.parent.is_symlink() or path.is_symlink():
                raise ValueError("Refusing to regenerate data/spec_index.json through a symlink")
            # Concurrent readers must never see a partially written index.
            temp = NamedTemporaryFile(dir=path.parent, delete=False)
            pending = Path(temp.name)
            try:
                with temp:
                    temp.write((json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode())
                pending.replace(path)
            finally:
                if pending.exists():
                    pending.unlink()
        elif not path.is_file() or _json(path) != index:
            raise ValueError("data/spec_index.json missing or stale, regenerate it")
        return index
    except OSError as error:
        raise ValueError(str(error)) from error
