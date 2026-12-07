import os
import tempfile
import unittest

from lib import branch_info


class TestBranchInfo(unittest.TestCase):
    def test_regular_git_head(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, ".git"))
            with open(os.path.join(tmp, ".git", "HEAD"), "w", encoding="utf-8") as f:
                f.write("ref: refs/heads/dev\n")
            self.assertEqual(branch_info.dev_branch(tmp), "dev")
            self.assertEqual(branch_info.label("1:1 Scale", tmp), "1:1 Scale [dev]")
            self.assertEqual(branch_info.scoped_id("FusionScale_ScaleView", tmp), "FusionScale_ScaleView_dev")

    def test_main_and_master_are_production(self):
        for branch in ("main", "master"):
            with tempfile.TemporaryDirectory() as tmp:
                os.makedirs(os.path.join(tmp, ".git"))
                with open(os.path.join(tmp, ".git", "HEAD"), "w", encoding="utf-8") as f:
                    f.write(f"ref: refs/heads/{branch}\n")
                self.assertEqual(branch_info.dev_branch(tmp), "")
                self.assertEqual(branch_info.label("1:1 Scale", tmp), "1:1 Scale")

    def test_missing_git_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(branch_info.read_git_branch(tmp), "")


if __name__ == "__main__":
    unittest.main()
