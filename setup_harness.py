"""Install a local copy of the game development harness. Never run destination code."""
import argparse
from pathlib import Path
import sys

if sys.version_info < (3, 13):
    sys.exit("GameDevHarness requires Python 3.13 or newer. Run this command with python3.13.")

sys.dont_write_bytecode = True

from template.scripts.sync_agents import ROLES, SKILLS, sync

HERE = Path(__file__).resolve().parent
KIT = HERE / "template"

# An explicit inventory keeps caches, local settings and evidence out of new games.
BASE_FILES = """
.python-version AGENTS.md CLAUDE.md GDD.md IMPLEMENTATION_PLAN.md
data/tuning.json data/story_state.json data/spec_index.json
docs/rulings.md docs/WORKFLOW.md docs/SCENARIOS.md
docs/features/TEMPLATE.md docs/features/GATE_TEMPLATE.md
docs/narrative/FOUNDATION.md docs/narrative/CANON.md docs/narrative/MISSION_TEMPLATE.md docs/narrative/CUTSCENE_TEMPLATE.md
scripts/harness.py scripts/spec.py scripts/sync_agents.py
""".split()


def inventory():
    sync(KIT)
    files = list(BASE_FILES)
    for role in ROLES:
        files.extend([f".codex/agents/{role}.toml", f".claude/agents/{role}.md"])
    for skill in SKILLS:
        files.extend([f".agents/skills/{skill}/SKILL.md", f".claude/skills/{skill}/SKILL.md"])
    return {name: (KIT / name).read_bytes() for name in sorted(files)}


def install(destination, dry_run=False):
    if destination.is_symlink():
        raise ValueError("Use a real project directory as the destination")
    root = destination.resolve()
    if HERE == root or HERE in root.parents:
        raise ValueError("Choose a game directory outside this harness distribution")
    contents = inventory()
    conflicts = []
    for name in contents:
        path = root / name
        if path.is_symlink() or path.resolve() != path or path.exists():
            conflicts.append(name)
        elif any(parent.exists() and not parent.is_dir() for parent in path.parents):
            conflicts.append(name)
    if conflicts:
        raise ValueError("No files written. Existing paths or symlinks: " + ", ".join(conflicts)
                         + "\nGenerate into an empty sibling folder and merge the files you need.")
    print(("Preview " if dry_run else "Installing ") + str(root))
    for name, data in contents.items():
        if dry_run:
            print("  " + name)
        else:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as output:
                output.write(data)
    if not dry_run:
        print(f"Installed {len(contents)} files. No Git commands were run.")
        print("In the project run python3.13 scripts/harness.py check")
        print("Open that folder in your agent host and use the start-game skill.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="preview all paths and check for collisions")
    args = parser.parse_args()
    try:
        install(args.directory.expanduser(), args.dry_run)
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"Install error: {error}")
