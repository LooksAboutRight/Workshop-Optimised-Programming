"""Files of a release keep opening (docs/wop_03_conventions.md): the examples as they were shipped with 0.1.0."""

import unittest
from pathlib import Path

from wop.adapters.machine_files import load_machine
from wop.adapters.post_files import load_post_file
from wop.adapters.project_files import load_project

RELEASE_0_1_0 = Path(__file__).parent / "data" / "release_0_1_0"


class OldFilesTest(unittest.TestCase):
    def test_the_files_of_0_1_0_still_open(self):
        for pattern, load in (("*.wop.json", load_project), ("*.machine.json", load_machine), ("*.post.ini", load_post_file)):
            paths = sorted(RELEASE_0_1_0.rglob(pattern))
            self.assertTrue(paths, pattern)
            for path in paths:
                with self.subTest(file=path.name):
                    load(path)


if __name__ == "__main__":
    unittest.main()
