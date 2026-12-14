"""Check or rebuild the Claude and Codex mirrors from one set of instructions."""
import argparse
import json
from pathlib import Path
import sys

if sys.version_info < (3, 13):
    sys.exit("GameDevHarness requires Python 3.13 or newer. Run this command with python3.13.")

SKILLS = ("start-game", "implement", "modeling-blender", "modeling-sculta", "narrative-ink", "story-interview",
          "engine-godot", "engine-unreal")
ROLES = ("game-designer", "developer", "modeler", "writer", "reviewer", "play-tester")
ROOT = Path(__file__).resolve().parents[1]


def mirrors(root):
    yield "CLAUDE.md", (root / "AGENTS.md").read_text(encoding="utf-8")
    for name in SKILLS:
        skill = (root / f".agents/skills/{name}/SKILL.md").read_text(encoding="utf-8")
        if not skill.startswith(f"---\nname: {name}\ndescription: ") or "\n---\n" not in skill:
            raise ValueError(f"{name}: expected skill name and description")
        yield f".claude/skills/{name}/SKILL.md", skill
    for name in ROLES:
        source = root / ".claude/agents" / (name + ".md")
        header, instructions = source.read_text(encoding="utf-8").split("\n---\n", 1)
        lines = header.splitlines()
        if (len(lines) != 3 or lines[:2] != ["---", "name: " + name]
                or not lines[2].startswith("description: ") or "'''" in instructions):
            raise ValueError(f"{source}: expected a name and plain single-line description")
        description = lines[2][len("description: "):].strip()
        if not description or not instructions.strip() or ": " in description or " #" in description:
            raise ValueError(f"{source}: use a plain description and nonempty instructions")
        yield f".codex/agents/{name}.toml", (
            f'name = "{name}"\n'
            f'description = {json.dumps(description, ensure_ascii=False)}\n'
            f"developer_instructions = '''\n{instructions.strip()}\n'''\n"
        )


def sync(root, write=False):
    changed = []
    for name, content in list(mirrors(root)):
        path = root / name
        if path.resolve() != path.absolute():
            raise ValueError(f"Refusing to follow a symlink to {name}")
        if path.is_file() and path.read_text(encoding="utf-8") == content:
            continue
        changed.append(name)
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    if changed and not write:
        raise ValueError("out of sync: " + ", ".join(changed))
    return changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="overwrite derived files in this project")
    try:
        changed = sync(ROOT, parser.parse_args().write)
        print("Updated " + ", ".join(changed) if changed else "Agent mirrors match.")
    except (OSError, ValueError) as error:
        sys.exit(f"Agent definitions: {error}")
