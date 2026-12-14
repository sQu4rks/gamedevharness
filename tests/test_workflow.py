"""Drive the installed checker in isolated projects, including restarts between verdicts."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE = "M0-GATE | M0 | - | - | - | open | -"
ACTIVE = "F-001 | M0 | - | movement | - | active | -"
DONE = "F-001 | M0 | - | movement | - | done | fffffff"
BUILD = ("BRIEF READY", "BUILD GREEN aaaaaaa")
MERGE = BUILD + ("REVIEW PASS aaaaaaa", "PLAYTEST PASS aaaaaaa", "MERGE fffffff")


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.project = Path(scratch.name) / "trial game"
        shutil.copytree(ROOT / "template", self.project)
        self.plan = self.project / "IMPLEMENTATION_PLAN.md"
        self.cli("index")

    def cli(self, action="next", success=True):
        result = subprocess.run([sys.executable, "-B", "scripts/harness.py", action],
                                cwd=self.project, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout)
        if not success:
            self.assertIn("Harness error:", result.stdout)
        return result.stdout

    def board(self, *rows, archived=()):
        template = (ROOT / "template/IMPLEMENTATION_PLAN.md").read_text(encoding="utf-8")
        introduction, header = template.split("## Board\n")
        features = [row.split()[0] for row in rows if row.startswith("F-")]
        cards = "".join("### {} — Fixture\n".format(name) for name in [*archived, *features])
        board = "".join("| " + row + " |\n" for row in rows)
        self.plan.write_text(introduction + cards + "\n## Board\n" + header + board, encoding="utf-8")

    def append(self, *records, item="F-001"):
        path = self.project / "docs/features" / (item + ".md")
        with path.open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write("RESULT " + record + "\n")

    def test_feature_merge_and_gate_unlock_next_milestone(self):
        self.board(ACTIVE.replace("active", "open"), GATE)
        self.assertIn("NEXT F-001", self.cli())
        self.board(ACTIVE, GATE)
        self.append(*MERGE[:-1])
        self.assertIn("RESUME F-001 (MERGE", self.cli())
        self.append(MERGE[-1])
        later = ("F-101 | M1 | M0 | ui | - | open | -", "M1-GATE | M1 | - | - | - | open | -")
        self.board(DONE, GATE, *later)
        self.assertIn("GATE DUE M0-GATE", self.cli())
        self.board(DONE, GATE.replace("open | -", "done | fffffff"), *later)
        self.cli("check", success=False)  # A board tick alone cannot unlock M1.
        self.append("GATE PASS fffffff", item="M0-GATE")
        self.assertIn("NEXT F-101", self.cli())

    def test_gate_failure_requires_a_fix_card_before_rerun(self):
        self.append(*MERGE)
        self.append("GATE FAIL fffffff F-090", item="M0-GATE")
        self.board(DONE, GATE)
        self.cli(success=False)
        fix = "F-090 | M0 | F-001 | movement | gate-fix | open | -"
        self.board(DONE, fix.replace("gate-fix", "-"), GATE)
        self.cli(success=False)
        self.board(DONE, fix, GATE)
        self.assertIn("NEXT F-090", self.cli())
        self.append(*MERGE[:-1], "MERGE ccccccc", item="F-090")
        self.board(DONE, fix.replace("open | -", "done | ccccccc"), GATE)
        self.assertIn("GATE DUE M0-GATE", self.cli())
        self.append("GATE FAIL ccccccc", item="M0-GATE")
        self.board(DONE, fix.replace("open | -", "done | ccccccc"), GATE.replace("open", "stopped"))
        self.assertIn("STOPPED M0-GATE", self.cli())

    def test_gate_fix_can_split_without_rewriting_the_gate_failure(self):
        self.append(*MERGE)
        self.append("GATE FAIL fffffff F-090", item="M0-GATE")
        self.append(*BUILD, "REVIEW FAIL aaaaaaa", "FIX GREEN bbbbbbb", "REVIEW FAIL bbbbbbb",
                    "SPLIT F-090a F-090b", item="F-090")
        first = "F-090a | M0 | F-001 | movement | gate-fix | open | -"
        second = "F-090b | M0 | F-090a | movement | gate-fix | open | -"
        self.board(DONE, first, GATE, archived=("F-090",))
        self.cli(success=False)  # Missing second successor.
        self.board(DONE, first, second, GATE, archived=("F-090",))
        self.assertIn("NEXT F-090a", self.cli())
        self.board(DONE, first, GATE, archived=("F-090", "F-090b"))
        self.append("SPLIT F-090 F-090a", item="F-090b")
        self.assertIn("cyclic", self.cli(success=False))

    def test_off_board_heading_requires_a_split_to_real_successors(self):
        first = "F-001a | M0 | - | ui | - | open | -"
        second = "F-001b | M0 | F-001a | ui | - | open | -"
        self.board(first, GATE, archived=("F-001",))
        self.cli(success=False)  # No record.
        self.append("SPLIT F-001a F-001b")
        self.cli(success=False)  # No second child.
        self.board(first, second, GATE, archived=("F-001",))
        self.assertIn("NEXT F-001a", self.cli())
        self.append("BUILD GREEN aaaaaaa")
        self.cli(success=False)  # SPLIT must be the final result.

    def test_lost_row_and_heading_cannot_hide_a_stopped_feature(self):
        self.board(DONE, GATE)
        self.append(*MERGE)
        self.append(*BUILD, "REVIEW FAIL aaaaaaa", "FIX GREEN bbbbbbb",
                    "REVIEW FAIL bbbbbbb", item="F-002")
        self.assertIn("F-002.md: missing feature heading", self.cli(success=False))

    def test_recorded_gate_cannot_disappear(self):
        self.board(DONE, GATE)
        self.append(*MERGE)
        self.append("GATE PASS fffffff", item="M1-GATE")
        self.assertIn("M1-GATE.md: missing milestone gate", self.cli(success=False))

    def test_unassigned_gate_fix_is_not_eligible(self):
        self.append(*MERGE)
        card = "F-090 | M0 | F-001 | ui | gate-fix | open | -"
        self.board(DONE, card.replace("gate-fix", "-"), GATE)
        self.assertIn("NEXT F-090", self.cli())
        self.board(DONE, card, GATE)
        self.cli(success=False)

    def test_failure_counts_are_independent_and_survive_restart(self):
        self.board(ACTIVE, GATE)
        self.append(*BUILD, "REVIEW PASS aaaaaaa", "PLAYTEST FAIL aaaaaaa",
                    "FIX GREEN bbbbbbb", "REVIEW FAIL bbbbbbb")
        self.assertIn("FIX, REVIEW=1, PLAYTEST=1", self.cli())
        self.append("FIX GREEN ccccccc", "REVIEW PASS ccccccc")
        self.assertIn("PLAYTEST, REVIEW=0, PLAYTEST=1", self.cli())
        self.append("PLAYTEST FAIL ccccccc")
        self.cli(success=False)  # Must acknowledge the stop on the board.
        self.board(ACTIVE.replace("active", "stopped"), GATE)
        self.assertIn("STOPPED F-001", self.cli())
        self.append("FIX GREEN ddddddd")
        self.cli(success=False)

    def test_hook_change_invalidates_prior_approval(self):
        self.board(ACTIVE, GATE)
        self.append(*BUILD, "REVIEW PASS aaaaaaa", "FIX GREEN bbbbbbb")
        self.assertIn("RESUME F-001 (REVIEW", self.cli())
        self.append("REVIEW PASS aaaaaaa")
        self.cli("check", success=False)

    def test_revert_reopens_fix(self):
        self.board(DONE, GATE)
        self.append(*MERGE, "REVERT bbbbbbb")
        self.cli(success=False)
        self.board(ACTIVE, GATE)
        self.assertIn("RESUME F-001 (FIX", self.cli())

    def test_dependency_order_and_cycle(self):
        first = "F-001 | M0 | F-002a-i | movement | - | open | -"
        other = "F-002a-i | M0 | - | toolchain | no-brief | open | -"
        self.board(first, other, GATE)
        self.assertIn("NEXT F-002a-i", self.cli())
        self.board(first, other.replace("M0 | -", "M0 | F-001"), GATE)
        self.cli(success=False)
        self.board(first, other.replace("open", "active"), GATE)
        self.assertIn("RESUME F-002a-i (BUILD", self.cli())
        self.append("BUILD GREEN aaaaaaa", item="F-002a-i")
        self.assertIn("RESUME F-002a-i (REVIEW", self.cli())

    def test_asset_card_is_marked_and_follows_the_normal_pipeline(self):
        model = "F-001 | M0 | - | models | asset | open | -"
        self.board(model, GATE)
        self.assertIn("NEXT F-001 (asset)", self.cli())
        self.board(model.replace("open", "active"), GATE)
        self.append(*BUILD)
        self.assertIn("RESUME F-001 (REVIEW, REVIEW=0, PLAYTEST=0, asset)", self.cli())
        self.board(model.replace("asset", "assets"), GATE)
        self.cli(success=False)

    def test_narrative_card_is_marked_and_follows_the_normal_pipeline(self):
        story = "F-001 | M0 | - | dialogue | narrative | open | -"
        self.board(story, GATE)
        self.assertIn("NEXT F-001 (narrative)", self.cli())
        self.board(story.replace("open", "active"), GATE)
        self.append(*BUILD)
        self.assertIn("RESUME F-001 (REVIEW, REVIEW=0, PLAYTEST=0, narrative)", self.cli())
        self.append("REVIEW FAIL aaaaaaa")
        self.assertIn("RESUME F-001 (FIX, REVIEW=1, PLAYTEST=0, narrative)", self.cli())
        self.board(story.replace("narrative", "story"), GATE)
        self.cli(success=False)

    def test_card_cannot_be_both_asset_and_narrative(self):
        both = "F-001 | M0 | - | cutscene | asset, narrative | open | -"
        self.board(both, GATE)
        self.assertIn("F-001: check systems or flags", self.cli(success=False))
        self.board(both.replace("asset, narrative", "narrative, P"), GATE)
        self.assertIn("NEXT F-001 (narrative)", self.cli())

    def test_invalid_story_state_fails_check(self):
        registry = self.project / "data/story_state.json"
        registry.write_text('{"met_mara":{"type":"bool","default":0,"source":"§8.2"}}', encoding="utf-8")
        self.assertIn("default does not match type bool", self.cli("check", success=False))
        registry.write_text('{"met_mara":{"type":"bool","default":false,"source":"§8.2"}}', encoding="utf-8")
        self.cli("check")

    def test_parallel_cards_require_both_flags_and_disjoint_systems(self):
        second = "F-002 | M0 | - | audio, ui | P | active | -"
        self.board(ACTIVE, second, GATE)
        self.cli(success=False)
        parallel = ACTIVE.replace("- | active", "P | active")
        self.board(parallel, second, GATE)
        self.assertIn("F-002", self.cli())
        self.board(parallel, second.replace("ui", "movement"), GATE)
        self.cli(success=False)
