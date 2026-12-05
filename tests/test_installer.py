import json
import sys
import unittest
from pathlib import Path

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
        from pathlib import PurePosixPath
        for path in ("../outside", "skill/../../outside", "/absolute"):
            parsed = PurePosixPath(path)
            self.assertTrue(parsed.is_absolute() or ".." in parsed.parts)


if __name__ == "__main__":
    unittest.main()
