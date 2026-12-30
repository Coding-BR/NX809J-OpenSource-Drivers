# SPDX-License-Identifier: GPL-2.0-only
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.verify_git_tree import tree_id


class GitTreeTest(unittest.TestCase):
    def test_matches_git_and_detects_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tree"
            root.mkdir()
            (root / "foo").mkdir()
            (root / "foo" / "ação").write_text("conteúdo")
            (root / "foo.txt").write_text("arquivo")
            executable = root / "run"
            executable.write_text("#!/bin/sh\n")
            executable.chmod(0o755)
            os.symlink("foo/ação", root / "link")
            git = Path(tmp) / "git"
            subprocess.run(["git", "init", "-q", str(git)], check=True)
            env = {**os.environ, "GIT_WORK_TREE": str(root), "GIT_DIR": str(git / ".git")}
            subprocess.run(["git", "add", "-A"], env=env, check=True, cwd=root)
            expected = subprocess.check_output(["git", "write-tree"], env=env, text=True).strip()
            actual, counts = tree_id(root)
            self.assertEqual(actual, expected)
            self.assertEqual(counts, {"directories": 1, "files": 3, "symlinks": 1})
            executable.chmod(0o644)
            self.assertNotEqual(tree_id(root)[0], expected)
            executable.chmod(0o755)
            (root / "foo.txt").write_text("alterado")
            self.assertNotEqual(tree_id(root)[0], expected)


if __name__ == "__main__":
    unittest.main()
