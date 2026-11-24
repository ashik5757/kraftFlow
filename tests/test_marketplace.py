"""The marketplace file, checked against the plugin manifest it lists.

A person adds this repository as a marketplace and installs the plugin by the
entry's name, so the entry must carry the manifest's name, point at the
repository root, and leave the version to the manifest alone: where both files
set one, the manifest's wins and the validator warns.

These tests read JSON only. Whether the listing installs is the install's to
show; what is checked here is that the two files agree on what they share.
"""

import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PLUGIN_DIR = os.path.join(ROOT, ".claude-plugin")
MARKETPLACE = os.path.join(PLUGIN_DIR, "marketplace.json")
MANIFEST = os.path.join(PLUGIN_DIR, "plugin.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class MarketplaceTest(unittest.TestCase):
    def setUp(self):
        self.marketplace = load(MARKETPLACE)
        self.manifest = load(MANIFEST)

    def entry(self):
        plugins = self.marketplace.get("plugins")
        self.assertIsInstance(plugins, list)
        self.assertEqual(len(plugins), 1)
        return plugins[0]

    def test_marketplace_is_named_kraftflow(self):
        self.assertEqual(self.marketplace.get("name"), "kraftflow")

    def test_one_plugin_entry(self):
        self.entry()

    def test_entry_name_is_the_manifest_name(self):
        self.assertEqual(self.entry().get("name"), self.manifest["name"])

    def test_entry_source_is_the_repository_root(self):
        self.assertEqual(self.entry().get("source"), "./")

    def test_entry_sets_no_version(self):
        self.assertNotIn("version", self.entry())


if __name__ == "__main__":
    unittest.main()
