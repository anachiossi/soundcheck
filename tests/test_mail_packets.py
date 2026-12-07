"""test_mail_packets.py — one email with several documents is split, one with one document is kept whole
(pipeline/mail_packets.py), and the dates that pair Il colpo's sides with their day (pipeline/sides_by_date.py).
File names are made up in the productions' style (this repo is public).
Run (from the repo folder):
    python3 -m unittest discover -s tests -p "test_*.py"
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

from mail_packets import packets  # noqa: E402

try:
    from sides_by_date import STAMP_RE, main_unit_choice, name_date
except ImportError:  # pymupdf not installed here
    STAMP_RE = None


class PacketsTest(unittest.TestCase):
    def test_an_odg_with_its_sides_stays_one_email(self):
        names = ["FILM - ODG#7.pdf", "FILM - STRALCI DAY #7.pdf"]
        self.assertEqual(packets(names), [("", names)])

    def test_a_pdl_alone_stays_one_email(self):
        self.assertEqual(packets(["FILM_ PDL 02.11.pdf"]), [("", ["FILM_ PDL 02.11.pdf"])])

    def test_several_documents_become_one_packet_each(self):
        names = ["XX - OdgDAY_12_30.10.26.pdf", "XX - OdgDAY_13_02.11.26.pdf", "XX - Stralci_13_02.11.26.pdf",
                 "XX_ PDL 02.11.pdf", "XX_OverTime Week _11.pdf"]
        self.assertEqual(packets(names), [
            ("odg-12", ["XX - OdgDAY_12_30.10.26.pdf"]), ("odg-13", ["XX - OdgDAY_13_02.11.26.pdf"]),
            ("stralci-13", ["XX - Stralci_13_02.11.26.pdf"]), ("pdl", ["XX_ PDL 02.11.pdf"]),
            ("other", ["XX_OverTime Week _11.pdf"])])

    def test_two_files_with_the_same_label_are_both_kept(self):
        labels = [label for label, _ in packets(["A ODG 5.pdf", "B ODG 5.pdf", "C PDL.pdf"])]
        self.assertEqual(labels, ["odg-5", "odg-5b", "pdl"])


@unittest.skipIf(STAMP_RE is None, "pymupdf is not installed")
class SidesDatesTest(unittest.TestCase):
    def test_the_stamp_inside_gives_number_and_date(self):
        match = STAMP_RE.search("…\nday#55_Mar_03.11\n…")
        self.assertEqual((match.group(1), match.group(2), match.group(3)), ("55", "03", "11"))

    def test_the_name_gives_its_date_as_month_and_day(self):
        self.assertEqual(name_date(Path("XX - Stralci_54_02.11.26.pdf")), "11-02")
        self.assertIsNone(name_date(Path("XX - Stralci.pdf")))

    def test_the_main_units_sides_win_even_when_the_name_has_no_word_unita(self):
        # ODG #79 (7 Dec): "…_ALFIERI.pdf" and "…_DE FEUDIS.pdf", no "UNITÀ": De Feudis' were filed
        main, other = "XX - Stralci#79_07.12.26_ALFIERI.pdf", "XX - Stralci#79_07.12.26_DE FEUDIS.pdf"
        self.assertEqual(main_unit_choice(other, main, "ALFIERI"), "old")
        self.assertEqual(main_unit_choice(main, other, "ALFIERI"), "new")

    def test_no_unit_in_either_name_leaves_the_choice_to_the_other_rules(self):
        self.assertIsNone(main_unit_choice("XX - Stralci_55.pdf", "XX - Stralci_55 rev.pdf", "ALFIERI"))
        self.assertIsNone(main_unit_choice("XX - Stralci_55_ALFIERI.pdf", "XX - Stralci_55.pdf", ""))


class MapIsNotAnOdgTest(unittest.TestCase):
    def test_a_map_named_odg_is_never_read_as_a_call_sheet(self):
        from mail_packets import is_odg
        self.assertFalse(is_odg("IC - Mappa_ODG#65_17.11.26.pdf"))
        self.assertTrue(is_odg("IL COLPO ODG #65 del 17 Novembre 2026.pdf"))

    def test_an_email_with_one_odg_and_its_map_stays_one_packet(self):
        from mail_packets import packets
        names = ["IL COLPO ODG #65.pdf", "IC - Mappa_ODG#65_17.11.26.pdf", "IC - Stralci#65_17.11.26.pdf"]
        self.assertEqual(packets(names), [("", names)])


@unittest.skipIf(STAMP_RE is None, "pymupdf is not installed")
class OtherUnitNamesTest(unittest.TestCase):
    def test_the_2nd_units_names_come_from_the_schedule(self):
        import json
        import tempfile
        from sides_by_date import other_unit_names
        folder = Path(tempfile.mkdtemp())
        (folder / "schedule.json").write_text(json.dumps([
            {"day": 1, "scene_id": "1"}, {"day": 1, "scene_id": "2", "unit": "2nd", "unit_name": "De Rossi"},
            {"day": 2, "scene_id": "3", "unit": "2nd", "unit_name": "Splinter"}]))
        self.assertEqual(other_unit_names(folder), {"DE ROSSI", "SPLINTER"})


if __name__ == "__main__":
    unittest.main()
