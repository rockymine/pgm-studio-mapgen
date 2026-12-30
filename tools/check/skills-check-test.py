#!/usr/bin/env python3
"""One dead name of each kind is found, on a made-up studio: `python3 tools/check/skills-check-test.py`."""
import importlib.util
import re
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("skills_check", Path(__file__).with_name("skills-check.py"))
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)

STUDIO = CHECK.Studio(
    {"paths": {"/api/map/{slug}/render": {"get": {"parameters": [{"name": "slug"}, {"name": "side"}]}},
               "/api/map/{slug}": {"get": {}}},
     "components": {"schemas": {"Hill": {"properties": {"topRadius": {}}, "description": "A round hill."}}}},
    [{"name": "piece off goal", "rule": "PR1"}],
    [{"name": "small-hill", "group": "sketch"}],
    [{"name": "Red Sand"}, {"name": "Podzol"}])

LIVE = """
`GET /map/{slug}/render?side=1` `…/render` `side=2` `piece off goal` `topRadius` `hill` `render` `red sand` `podzol`
The example `small-hill`.

```json
{"topRadius": 3}
```

## Checks

- `piece off goal`
"""

DEAD = {
    "a route": ("`GET /map/{slug}/nothing`", "route"),
    "a route cut short": ("`GET …/nothing`", "route"),
    "a parameter of a route": ("`…/render?mold=all`", "parameter"),
    "a parameter alone": ("`upside=true`", "parameter"),
    "a rule under Checks": ("## Checks\n\n- `tree off goal`", "rule"),
    "a rule elsewhere": ("It breaks `tree off goal`.", "rule"),
    "a field": ("`restsOnRoutes`", "field"),
    "a key": ("`sag: 2`", "field"),
    "a key in a block": ('```json\n{"sag": 2}\n```', "field"),
    "a lone word": ("It takes `jag`.", "word"),
    "an example": ("The example `big-hill`.", "example"),
}


class Names(unittest.TestCase):
    def test_what_the_studio_has_passes(self):
        self.assertEqual([], list(CHECK.faults(STUDIO, set(), LIVE)))

    def test_each_kind_of_dead_name_is_found(self):
        for what, (text, kind) in DEAD.items():
            with self.subTest(what):
                self.assertEqual([kind], [found for _, found, _ in CHECK.faults(STUDIO, set(), text)])


MAPS = {"last-chair": re.compile(r"(?<![\w-])last[- ]chair(?![\w-])", re.IGNORECASE)}

PAGE = """# Masks

## Definition

## Usage

### A part

```json mask
{"kind": "depth", "to": 1}
```
"""

WRONG = {
    "an unknown heading": "## Notes",
    "headings out of order": "## Usage\n\n## Fields",
    "a picture": "![a hill](hill.png)",
    "a map name": "It worked on Last Chair.",
    "a block without a slot": '```json\n{"kind": "depth"}\n```',
    "too many words": "word " * 901,
}


class Form(unittest.TestCase):
    def test_a_page_in_the_form_passes(self):
        self.assertEqual([], list(CHECK.form_faults(PAGE, MAPS)))

    def test_each_fault_of_form_is_found(self):
        for what, text in WRONG.items():
            with self.subTest(what):
                self.assertEqual(1, len(list(CHECK.form_faults(text, MAPS))))


class Words(unittest.TestCase):
    def test_the_old_word_for_a_map_is_a_fault(self):
        self.assertEqual([1, 2], [line for line, _ in CHECK.word_faults("Load the Board.\nTwo boards.")])

    def test_the_studio_word_in_code_passes(self):
        self.assertEqual([], list(CHECK.word_faults('An outline of type `board`.\n```json\n{"type": "board"}\n```')))


class Overview(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.page = Path(folder.name) / "SKILL.md"

    def test_a_page_alone_holds_an_example(self):
        self.assertEqual([], list(CHECK.overview_faults(self.page, PAGE)))

    def test_a_page_that_introduces_others_holds_none(self):
        self.page.with_name("masks.md").write_text("")
        self.assertEqual(1, len(list(CHECK.overview_faults(self.page, PAGE))))


class SignedOutStudio(unittest.TestCase):
    def test_a_refused_caller_is_told_apart_from_a_refused_sketch(self):
        def refuse(*_, **__):
            raise urllib.error.HTTPError("studio", 401, "no", {}, None)
        real = urllib.request.urlopen
        urllib.request.urlopen = refuse
        self.addCleanup(setattr, urllib.request, "urlopen", real)
        with self.assertRaises(CHECK.SignedOut):
            CHECK.findings("https://studio", {})


class Json(unittest.TestCase):
    def setUp(self):
        self.asked, self.real = [], CHECK.findings
        CHECK.findings = lambda studio, sketch: (self.asked.append(sketch) or ({"old", "new"}, None))
        self.addCleanup(setattr, CHECK, "findings", self.real)

    def test_a_block_is_added_where_its_slot_states(self):
        list(CHECK.json_faults("studio", PAGE, set()))
        self.assertEqual([{"kind": "depth", "to": 1}], self.asked[0]["paint"][0]["masks"])

    def test_a_recipe_of_blocks_is_placed_as_its_label(self):
        sketch = CHECK.sketch_of("recipe", {"kind": "blocks", "label": "tree", "parts": []})
        self.assertEqual("tree", sketch["dressing"]["pieces"][-1]["kind"])
        sketch = CHECK.sketch_of("recipe", {"kind": "blocks", "parts": []})
        self.assertEqual("object", sketch["dressing"]["pieces"][-1]["kind"])

    def test_a_new_finding_is_a_fault(self):
        faults = list(CHECK.json_faults("studio", PAGE, {"old"}))
        self.assertEqual(["POST /preview complains: new"], [fault for _, fault in faults])

    def test_a_refusal_is_a_fault(self):
        CHECK.findings = lambda studio, sketch: (set(), "400 unread")
        self.assertEqual(["POST /preview refuses it: 400 unread"],
                         [fault for _, fault in CHECK.json_faults("studio", PAGE, set())])

    def test_text_that_is_no_json_is_a_fault(self):
        faults = list(CHECK.json_faults("studio", "```json mask\n{\n```", set()))
        self.assertEqual(1, len(faults))


if __name__ == "__main__":
    unittest.main()
