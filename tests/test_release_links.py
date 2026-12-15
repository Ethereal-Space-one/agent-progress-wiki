"""Installation references should pin the same version as the package."""
import json
import re
import unittest
from pathlib import Path


class ReleaseLinks(unittest.TestCase):
    def test_install_versions(self):
        root = Path(__file__).resolve().parents[1]
        version = json.loads((root / "package.json").read_text(encoding="utf-8"))["version"]
        readme = (root / "README.md").read_text(encoding="utf-8")
        dsh = (root / "dsh/README.md").read_text(encoding="utf-8")
        for pattern, docs in (
            (r"/agent-progress-wiki/releases/tag/v([\w.+-]+)", readme),
            (r"agent-progress-wiki-v([\w.+-]+)\.zip", readme),
            (r"agent-progress-wiki-dsh@([\w.+-]+)", readme),
            (r"agent-progress-wiki-dsh-([\w.+-]+)\.tgz", dsh),
        ):
            with self.subTest(pattern=pattern):
                self.assertEqual(set(re.findall(pattern, docs)), {version})
