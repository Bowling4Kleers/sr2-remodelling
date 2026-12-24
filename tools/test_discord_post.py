import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path

import discord_post as d


class Post(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        d.ROOT = Path(folder.name)
        d.DATA = d.ROOT / "data"
        d.DATA.mkdir()
        d.time.sleep = lambda seconds: None
        os.environ["DISCORD_WEBHOOK"] = "https://example.test/hook"
        self.sent = []
        self.states = {"a/old": {"status": "finished"}, "a/new": {"status": "fixes"}}
        self.write()

    def write(self):
        plans = {"a/new": {"name": "New *lamp*", "tris": [1200, 3, 2, 1]}}
        (d.DATA / "state.json").write_text(json.dumps(self.states))
        (d.DATA / "plans.json").write_text(json.dumps(plans))

    def go(self, post=None):
        self.write()
        d.main(post or (lambda hook, cards: self.sent.append(cards)))

    def test_only_new_ones_and_once(self):
        self.go()
        self.assertEqual(self.sent, [])
        folder = d.ROOT / "remakes/a/new"
        folder.mkdir(parents=True)
        (folder / "latest_front.webp").touch()
        self.states["a/new"] = {
            "status": "finished", "by": "Sam", "folder": "remakes/a/new",
            "pictures": ["original_front.webp", "latest_back.webp", "latest_front.webp"],
        }
        self.go()
        self.go()
        self.assertEqual(len(self.sent), 1)
        card = self.sent[0][0]
        self.assertEqual(card["title"], r"New \*lamp\*")
        self.assertTrue(card["image"]["url"].endswith("/main/remakes/a/new/latest_front.webp"))
        for status in ("fixes", "finished"):
            self.states["a/new"]["status"] = status
            self.go()
        self.assertEqual(len(self.sent), 1)

    def test_failure_is_tried_again_and_many_are_split(self):
        self.go()
        self.states |= {f"SR2-{n:05d}": {"status": "finished"} for n in range(23)}

        def down(hook, cards):
            raise urllib.error.URLError("down")

        self.go(down)
        self.go()
        self.assertEqual([len(cards) for cards in self.sent], [10, 10, 3])
        self.assertTrue(self.sent[0][5]["url"].endswith("#model/5"))

    def test_without_webhook(self):
        os.environ["DISCORD_WEBHOOK"] = ""
        self.go()
        self.assertFalse((d.DATA / "announced.json").exists())


if __name__ == "__main__":
    unittest.main()
