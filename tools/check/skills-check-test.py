#!/usr/bin/env python3
"""One dead name of each kind is found, on a made-up studio: `python3 tools/check/skills-check-test.py`."""
import importlib.util
import unittest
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


if __name__ == "__main__":
    unittest.main()
