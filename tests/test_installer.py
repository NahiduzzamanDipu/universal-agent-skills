import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install


class InstallerTests(unittest.TestCase):
    def test_registry_ids_and_agent_references(self):
        data = install.load_registry()
        ids = [s["id"] for s in data["skills"]]
        self.assertEqual(len(ids), len(set(ids)))
        for agent in data["agents"].values():
            self.assertTrue(set(agent["skills"]).issubset(ids))

    def test_source_pins_are_full_sha(self):
        for item in install.load_registry()["skills"]:
            self.assertRegex(item["source"]["commit"], r"^[0-9a-f]{40}$")

    def test_agent_target_project_paths(self):
        data = install.load_registry()
        for agent_id, agent in data["agents"].items():
            target = install.agent_target(agent, False, Path("/tmp/sample-project"))
            expected = Path(agent["project_path"].replace("{project}/", ""))
            self.assertEqual(target.parts[-len(expected.parts):], expected.parts, agent_id)

    def test_source_paths_are_confined(self):
        for valid in ("SKILL.md", "LICENSE.txt", "scripts/helper.py", "assets/.keep"):
            parsed = install.safe_relative_path(valid)
            self.assertEqual(parsed.as_posix(), valid)

        unsafe_paths = (
            "",
            "../outside",
            "skill/../../outside",
            "/absolute",
            "//server/share/file",
            r"..\..\evil.txt",
            r"sub\..\..\evil.txt",
            "C:evil.txt",
            "C:/evil.txt",
            "sub/D:evil.txt",
            "file.txt:stream",
            "./SKILL.md",
            "a//b",
            "SKILL.md\x00.txt",
        )
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo-skill"
            dest.mkdir()
            valid_out = install.resolve_dest_path(dest, "scripts/helper.py")
            self.assertTrue(valid_out.is_relative_to(dest.resolve()))
            for path in unsafe_paths:
                with self.assertRaises(ValueError, msg=f"expected rejection for {path!r}"):
                    install.safe_relative_path(path)
                with self.assertRaises(ValueError, msg=f"expected resolve rejection for {path!r}"):
                    install.resolve_dest_path(dest, path)

    def test_fetch_skill_rejects_backslash_traversal(self):
        item = {
            "id": "demo-skill",
            "source": {
                "repository": "example/skills",
                "path": "skills/demo-skill",
                "commit": "a" * 40,
            },
        }
        tree_payload = json.dumps(
            {
                "tree": [
                    {
                        "path": r"skills/demo-skill/..\..\outside.txt",
                        "type": "blob",
                        "size": 12,
                    }
                ]
            }
        ).encode("utf-8")
        with mock.patch.object(install, "request_bytes", return_value=tree_payload):
            with self.assertRaisesRegex(ValueError, "Unsafe source path"):
                install.fetch_skill(item)


if __name__ == "__main__":
    unittest.main()
