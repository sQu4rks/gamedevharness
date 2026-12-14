"""Exercise actual Markdown, registry, and index files in fresh projects."""
import json
import tempfile
import unittest
from pathlib import Path

from template.scripts.spec import validate


def ruling(number, *annotations):
    parts = [f"R-{number:03d}", "2026-12-12", "GDD §1 §1.2", *annotations, "Q: Can I pause?"]
    return " · ".join(parts) + "\nRuling: Yes.\nWhy: The game runs offline.\n"


class SpecTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        (self.root / "docs").mkdir()
        (self.root / "data").mkdir()
        self.gdd = self.root / "GDD.md"
        self.log = self.root / "docs/rulings.md"
        self.tuning = self.root / "data/tuning.json"
        self.story = self.root / "data/story_state.json"
        self.index = self.root / "data/spec_index.json"
        self.gdd.write_text("Version 1.10 · revised\n## 1. Game\n### 1.2 Time\n", encoding="utf-8")
        self.log.write_text("# Decisions\n", encoding="utf-8")
        self.tuning.write_text("{}", encoding="utf-8")
        self.story.write_text("{}", encoding="utf-8")

    def test_first_run_and_drift(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            validate(self.root)
        initial = validate(self.root, write=True)
        self.assertEqual(["§1", "§1.2"], initial["gdd_sections"])
        self.assertEqual([], initial["ruling_ids"])
        self.log.write_text(ruling(1), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "stale"):
            validate(self.root)
        self.assertEqual(initial, json.loads(self.index.read_text(encoding="utf-8")))
        validate(self.root, write=True)
        self.assertEqual(["R-001"], validate(self.root)["ruling_ids"])

    def test_lifecycle_including_quoted_examples(self):
        edit = "GDD-EDIT-NEEDED"
        examples = "```text\n" + ruling(99, edit) + "```\n"
        text = (examples + ruling(1, edit, "SUPERSEDED by R-002")
                + ruling(2, edit, "supersedes R-001")
                + ruling(3, edit, "RESOLVED in GDD v1.9")
                + ruling(4).replace("Can I pause?", "What is · GDD-EDIT-NEEDED?")
                + "Do not interpret · SUPERSEDED by R-123 in this paragraph.")
        self.log.write_text(text, encoding="utf-8")
        self.tuning.write_text(json.dumps({
            "clock.pause": {"value": True, "source": "R-002"},
            "clock.tick": {"value": 0.5, "source": "§1.2"},
        }), encoding="utf-8")
        result = validate(self.root, write=True)
        self.assertEqual(["R-002"], result["gdd_edit_requests_open"])
        self.assertEqual({"R-003": "1.9"}, result["gdd_edit_requests_resolved"])
        self.assertEqual(["R-001"], result["gdd_edit_requests_moot"])
        self.assertEqual({"R-001": "R-002"}, result["superseded_ruling_ids"])

    def test_index_symlink_cannot_overwrite_the_design(self):
        try:
            self.index.symlink_to(self.gdd)
        except OSError as error:
            self.skipTest(f"Cannot create symlinks on this host: {error}")
        original = self.gdd.read_bytes()
        with self.assertRaisesRegex(ValueError, "symlink"):
            validate(self.root, write=True)
        self.assertEqual(original, self.gdd.read_bytes())

    def test_invalid_rulings(self):
        edit = "GDD-EDIT-NEEDED"
        for text in [
            ruling(1, "SUPERSEDED by R-002"), ruling(1) + ruling(2, "supersedes R-001"),
            ruling(1, "SUPERSEDED by R-002") + ruling(2, "supersedes R-001")
            + ruling(3, "supersedes R-001"),
            ruling(1, "supersedes R-001", "SUPERSEDED by R-001"),
            ruling(1, edit, "RESOLVED in GDD v1.11"), ruling(1, "RESOLVED in GDD v1.0"),
            ruling(1, edit, "RESOLVED in GDD v1.0", "SUPERSEDED by R-002")
            + ruling(2, "supersedes R-001"),
            ruling(1, "GDD-EDIT-NEEDED?"), ruling(1).replace("§1.2", "§7"),
            ruling(1).split("Why:")[0], ruling(1) + ruling(1), ruling(2),
        ]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.log.write_text(text, encoding="utf-8")
                validate(self.root, write=True)

    def test_stale_source_identifies_live_successor_without_replacing_index(self):
        validate(self.root, write=True)
        original = self.index.read_bytes()
        self.log.write_text(ruling(1, "SUPERSEDED by R-002")
                            + ruling(2, "supersedes R-001", "SUPERSEDED by R-003")
                            + ruling(3, "supersedes R-002"), encoding="utf-8")
        self.tuning.write_text('{"a":{"value":1,"source":"R-001"}}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "superseded R-001.*R-003"):
            validate(self.root, write=True)
        self.assertEqual(original, self.index.read_bytes())

    def test_invalid_tuning(self):
        for raw in [
            '[]', '{"x": {}}', '{"x":0,"x":{"value":1,"source":"§1"}}',
            '{"x":{"value":0,"value":1,"source":"§1"}}',
            '{"x":{"value":2,"source":"§99"}}', '{"x":{"value":1,"source":"R-001"}}',
            '{"x":{"value":1,"source":[]}}',
        ] + ['{"x":{"value":' + v + ',"source":"§1"}}'
             for v in ('NaN', '1e999', 'null', '"1"', '[]', '{}')]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.tuning.write_text(raw, encoding="utf-8")
                validate(self.root, write=True)

    def test_story_state_entries(self):
        self.log.write_text(ruling(1), encoding="utf-8")
        self.story.write_text(json.dumps({
            "met_mara": {"type": "bool", "default": False, "source": "§1.2"},
            "trust": {"type": "int", "default": 0, "source": "R-001"},
            "tide_level": {"type": "float", "default": 0.5, "source": "§1"},
            "chosen_route": {"type": "string", "default": "", "source": "§1"},
        }), encoding="utf-8")
        validate(self.root, write=True)
        self.story.write_text("{}", encoding="utf-8")
        validate(self.root)

    def test_invalid_story_state(self):
        def entry(**fields):
            base = {"type": "int", "default": 0, "source": "§1"}
            base.update(fields)
            return json.dumps({"trust": {k: v for k, v in base.items() if v is not None}})
        cases = [
            '[]', '{"trust": 0}', '{"trust":{"type":"int","default":0,"source":"§1"},"trust":{}}',
            entry(type="bool"), entry(type="int", default=True), entry(type="int", default=1.0),
            entry(type="float", default=1), entry(type="string", default=0),
            entry(type="bool", default="false"), entry(type="list"), entry(type=["int"]),
            entry(default=None), entry(source=None), entry(source="§99"), entry(source="R-001"),
            entry(source=["§1"]), entry(value=0), entry(note="extra"),
            '{"trust":{"type":"float","default":NaN,"source":"§1"}}',
            '{"trust":{"type":"float","default":1e999,"source":"§1"}}',
            '{"trust":{"type":"int","default":0,"default":1,"source":"§1"}}',
            json.dumps({"met.mara": {"type": "bool", "default": False, "source": "§1"}}),
            json.dumps({"": {"type": "bool", "default": False, "source": "§1"}}),
            json.dumps({"2nd": {"type": "bool", "default": False, "source": "§1"}}),
        ]
        for raw in cases:
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, "story_state.json"):
                self.story.write_text(raw, encoding="utf-8")
                validate(self.root, write=True)

    def test_story_state_rejects_superseded_source(self):
        self.log.write_text(ruling(1, "SUPERSEDED by R-002") + ruling(2, "supersedes R-001"),
                            encoding="utf-8")
        self.story.write_text('{"trust":{"type":"int","default":0,"source":"R-001"}}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "story_state.json: trust cites superseded R-001, check R-002"):
            validate(self.root, write=True)
        self.story.write_text('{"trust":{"type":"int","default":0,"source":"R-002"}}', encoding="utf-8")
        validate(self.root, write=True)

    def test_missing_story_state_registry(self):
        self.story.unlink()
        with self.assertRaisesRegex(ValueError, "story_state.json"):
            validate(self.root, write=True)
