"""paths.py on another person's machine: a fake home folder, no saved choice."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "paths.py"


class PathsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()

    def clone(self, rel, url):
        d = self.home / rel
        (d / ".git").mkdir(parents=True)
        (d / ".git" / "config").write_text(f'[remote "origin"]\n\turl = {url}\n')
        return d

    def run_paths(self, *args, cwd=None, **env):
        base = {"PATH": os.environ["PATH"], "HOME": str(self.home), "OE_SKILLS_PATHS": str(self.home / "paths.json")}
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=cwd or self.home,
                           env={**base, **env}, capture_output=True, text=True)
        return r.returncode, r.stdout.strip(), r.stderr

    def test_finds_and_remembers_the_only_clone(self):
        d = self.clone("code/lab/oe", "git@github.com:someone/OpenELIS-Global-2.git")
        self.clone("code/other", "https://github.com/x/OpenELIS-Global-2-notes.git")
        self.assertEqual(self.run_paths("app")[:2], (0, str(d)))
        self.assertIn(str(d), (self.home / "paths.json").read_text())
        self.assertEqual(self.run_paths("work")[1], str(d.parent / "claude-work"))

    def test_several_clones_need_a_choice(self):
        a = self.clone("a", "https://github.com/DIGI-UW/openelis-docker.git")
        b = self.clone("b", "https://github.com/me/openelis-docker")
        rc, out, err = self.run_paths("docker")
        self.assertEqual((rc, out), (3, ""))
        self.assertIn("save docker=", err)
        self.assertEqual(self.run_paths("docker", cwd=b)[1], str(b))
        self.run_paths("save", f"docker={a}")
        self.assertEqual(self.run_paths("docker", cwd=b)[1], str(a))
        self.assertEqual(self.run_paths("docker", OE_DOCKER_REPO=str(b))[1], str(b))

    def test_no_clone_says_what_to_do(self):
        rc, _, err = self.run_paths("app")
        self.assertEqual(rc, 3)
        self.assertIn("clone https://github.com/DIGI-UW/OpenELIS-Global-2.git", err)

    def test_nearest_claude_work_above_the_checkout(self):
        self.clone("oe/develop/app", "https://github.com/me/OpenELIS-Global-2.git")
        (self.home / "oe" / "claude-work").mkdir()
        self.assertEqual(self.run_paths("work")[1], str(self.home / "oe" / "claude-work"))


if __name__ == "__main__":
    unittest.main()
