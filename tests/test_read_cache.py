"""test_read_cache.py — the robot never reads the same PDF twice (pipeline/read_cache.py), and a call sheet's shots and
parts find their scene in the sides (pipeline/sides_by_date.py scene_and_base). Made-up files.
Run (from the repo folder):
    python3 -m unittest discover -s tests -p "test_*.py"
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

from read_cache import disk_cached  # noqa: E402


class ReadCacheTest(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.pdf = self.folder / "sheet.pdf"
        self.pdf.write_bytes(b"one")
        self.calls = []

        @disk_cached("test")
        def read(path, option=None):
            self.calls.append(path)
            return {"bytes": Path(path).read_bytes().decode(), "option": option}
        self.read = read

    def tearDown(self):
        os.environ.pop("READ_CACHE_DIR", None)

    def test_with_no_cache_folder_every_call_reads_the_pdf(self):
        self.read(self.pdf)
        self.read(self.pdf)
        self.assertEqual(len(self.calls), 2)

    def test_the_same_pdf_is_read_once_and_a_changed_pdf_again(self):
        os.environ["READ_CACHE_DIR"] = str(self.folder / "cache")
        first = self.read(self.pdf)
        self.assertEqual(self.read(self.pdf), first)
        self.assertEqual(len(self.calls), 1)
        self.pdf.write_bytes(b"two")   # a corrected PDF sent again
        self.assertEqual(self.read(self.pdf)["bytes"], "two")
        self.assertEqual(len(self.calls), 2)

    def test_other_arguments_are_kept_apart(self):
        os.environ["READ_CACHE_DIR"] = str(self.folder / "cache")
        self.assertEqual(self.read(self.pdf, option="a")["option"], "a")
        self.assertEqual(self.read(self.pdf, option="b")["option"], "b")
        self.assertEqual(len(self.calls), 2)


try:
    from sides_by_date import scene_and_base
except ImportError:  # pymupdf not installed here
    scene_and_base = None


@unittest.skipIf(scene_and_base is None, "pymupdf is not installed")
class SceneAndBaseTest(unittest.TestCase):
    def test_shots_and_parts_also_count_as_their_scene(self):
        self.assertIn("663", scene_and_base("663inq4A"))
        self.assertIn("271", scene_and_base("271pt1"))
        self.assertTrue({"526C", "526"} <= scene_and_base("526Cfine"))
        self.assertIn("624A", scene_and_base("624Apt"))


if __name__ == "__main__":
    unittest.main()
