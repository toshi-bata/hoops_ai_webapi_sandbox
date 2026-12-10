"""SDK-free tests for resolving HOOPS_AI_TUTORIALS_DIR (and the deprecated HOOPS_AI_NOTEBOOK_DIR).

Run from the repository root with either:
    python -m unittest discover -s tests
    python -m pytest tests
"""

import logging
import os
import pathlib
import sys
import unittest
from unittest import mock

REPO_DIR = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))

import core  # noqa: E402

NEW = core.TUTORIALS_DIR_ENV
OLD = core.LEGACY_NOTEBOOK_DIR_ENV


class TutorialsDirTests(unittest.TestCase):
    def setUp(self):
        core._legacy_notebook_dir_warned = False
        env = {k: v for k, v in os.environ.items() if k not in (NEW, OLD)}
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_new_name_wins_over_old_without_warning(self):
        os.environ[NEW] = "/tutorials"
        os.environ[OLD] = "/old/notebooks"
        with self.assertNoLogs(core.logger, level=logging.WARNING):
            self.assertEqual(core.get_tutorials_dir(), pathlib.Path("/tutorials"))

    def test_old_name_uses_parent_when_new_is_unset_or_empty_and_warns_once(self):
        os.environ[NEW] = ""
        os.environ[OLD] = "/old/notebooks"
        with self.assertLogs(core.logger, level=logging.WARNING) as logs:
            self.assertEqual(core.get_tutorials_dir(), pathlib.Path("/old"))
            del os.environ[NEW]
            self.assertEqual(core.get_tutorials_dir(), pathlib.Path("/old"))
        self.assertEqual(len(logs.records), 1)
        self.assertIn(
            f"{OLD} is deprecated; use {NEW} "
            "(the folder that contains notebooks/ and packages/)",
            logs.output[0],
        )

    def test_error_names_new_variable_when_neither_is_set(self):
        with self.assertRaises(RuntimeError) as ctx:
            core.get_tutorials_dir()
        self.assertIn(NEW, str(ctx.exception))
        self.assertNotIn(OLD, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
