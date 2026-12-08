"""test_read_odg_il_colpo.py — the ODG reader for Il colpo's layout (pipeline/read_odg_il_colpo.py), with the
lines laid out as those PDFs print them. Names, scenes and notes are made up (this repo is public).
Run (from the repo folder):
    python3 -m unittest discover -s tests -p "test_*.py"
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

try:
    from odg_reader import odg_reader_for
    from read_odg import read_odg
    from read_odg_il_colpo import read_odg_il_colpo, read_il_colpo
except ImportError:  # pymupdf not installed here
    read_il_colpo = None

HEADER = ["ODG #20 di 60 Sabato 24 Ottobre 2026 Settimana #4", "CONVOCAZIONE", "09:00", "PROVE", "09:15",
          "PRONTI A GIRARE DRONE", "09:15", "FINE RIPRESE", "16:30", "FINE LAVORAZIONE", "17:00"]
TABLE = ["SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
         "12", "E", "G", "SCUOLA", "The front of the school.", "3", "-", "1/8", "09:15", "09:45",
         "13pt1", "I", "G", "SCUOLA/Corridoi", "A father shows his son the school,", "and the boy runs off.",
         "3", "8, 19", "1 6/8", "09:45", "12:00",
         "TOT PGS.", "1 7/8"]
CAST = ["CAST", "ID", "RUOLO", "NOME", "SCENE", "SET",
        "8", "PADRE", "Actor One", "13pt1", "07:20", "08:20",
        "19", "FIGLIO (M)", "Actor Two", "13pt1", "09:40", "-",
        "CONVOCAZIONE FIGURAZIONI SPECIALI TOT. 1", "ID.", "RUOLO", "SET",
        "ID.90", "BIDELLA (Actor Three)", "12 - 13pt", "08:10",
        "CONVOCAZIONE MINORI TOT. 2"]
NEEDS = ["FABBISOGNI", "PROPS",
         "13pt1: Toy monster 12 - 13pt1: School bags, Phones,", "Newspapers",
         "ATTREZZATURE SPECIALI", "12: DRONE sul set ore 08:30",
         "PRODUZIONE", "Blockers sul set ore 9:00",
         "Direttore di Produzione: Someone"]
ADVANCE = ["Programma del giorno successivo Lunedì 26 ottobre 2026 orario di lavorazione 10:00 - 18:00",
           "SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
           "40", "E", "T", "CIMITERO", "A family in mourning.", "1", "1, 2", "4/8",
           "TOT PGS.", "4/8",
           "FABBISOGNI SPECIALI del giorno successivo", "ATTREZZATURE SPECIALI", "HAZE MACHINE",
           "Person Name (Coordinamento) 320 000 0000", "CANALI RADIO:1) regia"]
ODG = HEADER + TABLE + CAST + NEEDS + ADVANCE


@unittest.skipIf(read_il_colpo is None, "pymupdf not installed")
class IlColpoLayoutTest(unittest.TestCase):
    def test_a_film_gets_the_main_reader_unless_its_settings_choose_another(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIs(odg_reader_for(folder), read_odg)  # no settings.json (like LBE: no "odg_reader")
            settings = Path(folder) / "settings.json"
            settings.write_text(json.dumps({"odg_reader": "il-colpo"}), encoding="utf-8")
            self.assertIs(odg_reader_for(folder).func, read_odg_il_colpo)  # with the film's main_unit
            settings.write_text(json.dumps({"odg_reader": "nonsense"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                odg_reader_for(folder)

    def test_a_second_unit_on_the_next_day_is_kept_apart(self):
        unit_table = ["Programma del giorno successivo Mercoledì 4 Novembre 2026 orario di lavorazione 14:00 – 22:00 // 08:00 – 16:00",
                      "SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
                      "UNIT MAIN 14:00 – 22:00",
                      "20", "I", "T", "GYM/Ring", "Two friends meet.", "9", "1, 9", "2 2/8",
                      "UNIT ROSSI 08:00 – 16:00",
                      "30A", "E", "G", "PETROL STATION", "The kids watch.", "15", "3, 47", "1 1/8",
                      "TOT PGS.", "2 2/8 + 1 1/8"]
        odg = read_il_colpo(HEADER + TABLE + CAST + unit_table, main_unit="MAIN")
        next_day = odg["advance"]
        self.assertEqual((next_day["call"], next_day["wrap"]), ("14:00", "22:00"), "the main unit's hours")
        self.assertEqual(next_day["second_unit"], {"name": "Rossi", "call": "08:00", "wrap": "16:00"})
        units = {s["scene_id"]: s.get("unit") for s in next_day["scenes"]}
        self.assertEqual(units, {"20": None, "30A": "2nd"})
        self.assertEqual(odg["unit_warnings"], [])

    def test_unita_with_an_accent_is_a_unit_and_the_table_goes_on_after_its_total(self):
        table = ["Programma del giorno successivo Mercoledì 4 Novembre 2026 orario di lavorazione 14:00 – 22:00",
                 "SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
                 "UNITÀ MAIN 14:00 – 22:00", "20", "I", "T", "GYM", "Meet.", "9", "1", "2/8",
                 "TOT PGS. UNITA’ MAIN", "2/8",
                 "UNITÀ ROSSI 08:00 – 16:00", "30", "E", "G", "STATION", "Watch.", "15", "3", "1/8", "TOT PGS."]
        units = {s["scene_id"]: s.get("unit") for s in read_il_colpo(HEADER + TABLE + CAST + table, main_unit="MAIN")["advance"]["scenes"]}
        self.assertEqual(units, {"20": None, "30": "2nd"})

    def test_one_actor_in_two_roles_belongs_to_the_first_role(self):
        cast = ["CAST", "ID", "RUOLO", "NOME", "SCENE", "SET", "11", "MIRKO/MIRKETTO", "Actor Two", "20", "07:00", "08:00", "FABBISOGNI"]
        person = next(c for c in read_il_colpo(HEADER + TABLE + cast)["cast"] if c["id"] == "11")
        self.assertEqual((person["role"], person["actor"], person["also_plays"]), ("MIRKO", "Actor Two", ["MIRKETTO"]))

    def test_a_need_for_one_unit_goes_only_to_that_unit_scenes(self):
        unit_table = ["Programma del giorno successivo Mercoledì 4 Novembre 2026 orario di lavorazione 14:00 – 22:00",
                      "SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
                      "UNIT MAIN 14:00 – 22:00", "20", "I", "T", "GYM", "Meet.", "9", "1", "2/8",
                      "UNIT ROSSI 08:00 – 16:00", "30", "E", "G", "STATION", "Watch.", "15", "3", "1/8", "TOT PGS.",
                      "FABBISOGNI SPECIALI del giorno successivo",
                      "ATTREZZATURE SPECIALI", "STUNT COORDINATOR", "UNIT MAIN STUNT COORDINATOR",
                      "MEZZI DI SCENA", "UNIT ROSSI KIDS CAR", "CANALI RADIO:1) regia"]
        notes = read_il_colpo(HEADER + TABLE + CAST + unit_table, main_unit="MAIN")["advance"]["notes"]
        self.assertEqual(notes["20"], {"Camera": "STUNT COORDINATOR"}, "printed twice, kept once")
        self.assertEqual(notes["30"], {"Veicoli": "KIDS CAR"})

    def test_the_2nd_unit_printed_first_still_leaves_the_main_unit_its_own_call_and_scenes(self):
        # ODG #59 (9 Nov): the 2nd unit starts earlier and is printed first, "– orario" after the name,
        # "506 A" with a space, "I+E" for a detail shot
        header = ["ODG #59 di 88", "Lunedì 9 Novembre 2026", "Settimana #13",
                  "CONVOCAZIONE UNITÀ ROSSI", "CONVOCAZIONE UNITÀ MAIN", "10:30", "17:00",
                  "FINE LAVORAZIONE UNITÀ ROSSI", "FINE LAVORAZIONE UNITÀMAIN", "18:30", "01:00"]
        table = ["SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
                 "UNITÀ ROSSI – orario 10:30 – 18:30",
                 "506 A", "I", "G", "GYM", "Take the bag.", "17", "1, 2", "1", "12:15", "14:45",
                 "DETTAGLI", "107 A", "I+E", "N", "STREET/Car", "Opens the laptop.", "1", "3", "3/8",
                 "TOT PGS. 2 7/8",
                 "UNITÀ MAIN – orario 17:00 – 01:00",
                 "241 A", "E", "S", "GYM/Parking", "They ride away.", "13", "6", "2 4/8", "18:00", "21:00",
                 "TOT PGS.", "4 3/8"]
        odg = read_il_colpo(header + table + CAST, main_unit="MAIN")
        self.assertEqual((odg["call"], odg["wrap"]), ("17:00", "01:00"))
        self.assertEqual(odg["second_unit"], {"name": "Rossi", "call": "10:30", "wrap": "18:30"})
        units = {s["scene_id"]: (s.get("unit"), s["int_ext"]) for s in odg["scenes"]}
        self.assertEqual(units, {"506A": ("2nd", "INT"), "107A": ("2nd", "INT/EXT"), "241A": (None, "EXT")})
        self.assertEqual(odg["unit_warnings"], [])

    def test_light_and_set_on_one_line_and_a_spaced_part_are_still_read(self):
        # ODG #61 (11 Nov): "N PALAZZO…" (light + set on one line), "526C pt1" and "526 A"
        table = ["SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
                 "UNITA’ MAIN",
                 "526C pt1", "I", "N PALACE/Garage", "A shoot-out.", "17", "1, 2", "1", "22:15", "00:00",
                 "526 A", "I", "N PALACE/Garage", "Threats.", "17", "1, 2", "1 2/8", "20:00", "22:00",
                 "TOT PGS.", "2 2/8",
                 "UNITA’ ROSSI",
                 "527", "I", "N", "PALACE/Flat", "Smoke.", "17", "3", "5/8", "18:00", "19:30",
                 "TOT PGS.", "5/8"]
        odg = read_il_colpo(HEADER + table + CAST, main_unit="MAIN")
        scenes = {s["scene_id"]: (s.get("unit"), s["day_night"], s["set"]) for s in odg["scenes"]}
        self.assertEqual(scenes, {"526Cpt1": (None, "N", "PALACE/Garage"), "526A": (None, "N", "PALACE/Garage"),
                                  "527": ("2nd", "N", "PALACE/Flat")})

    def test_the_scenes_after_splinter_or_split_are_the_2nd_unit(self):
        for word, name in (("SPLINTER", "Splinter"), ("SPLIT", "Split")):
            table = ["SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
                     "20", "I", "G", "GYM", "Meet.", "9", "1", "2/8", "08:30", "10:30", "TOT PGS.", "2/8",
                     word,
                     "30 A", "I", "G", "STATION", "Watch.", "15", "3", "1/8", "08:45", "09:30", "TOT PGS.", "1/8"]
            odg = read_il_colpo(HEADER + table + CAST, main_unit="MAIN")
            self.assertEqual({s["scene_id"]: s.get("unit") for s in odg["scenes"]}, {"20": None, "30A": "2nd"})
            self.assertEqual(odg["second_unit"], {"name": name, "call": "", "wrap": ""})
            self.assertEqual(odg["unit_warnings"], [])

    def test_two_units_with_no_main_unit_set_say_which_was_taken(self):
        unit_table = ["Programma del giorno successivo Mercoledì 4 Novembre 2026 orario di lavorazione 14:00 – 22:00",
                      "SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
                      "UNIT MAIN 14:00 – 22:00", "20", "I", "T", "GYM", "Meet.", "9", "1", "2/8",
                      "UNIT ROSSI 08:00 – 16:00", "30", "E", "G", "STATION", "Watch.", "15", "3", "1/8", "TOT PGS."]
        odg = read_il_colpo(HEADER + TABLE + CAST + unit_table)
        self.assertEqual(len(odg["unit_warnings"]), 1)
        self.assertIn('"MAIN" taken as the main unit', odg["unit_warnings"][0])

    def test_the_header_gives_day_date_and_times(self):
        odg = read_il_colpo(ODG)
        self.assertEqual((odg["number"], odg["of_days"], odg["week"]), (20, 60, 4))
        self.assertEqual(odg["date"], "2026-10-24")
        self.assertEqual((odg["call"], odg["ready_to_shoot"], odg["end_of_shoot"], odg["wrap"]),
                         ("09:00", "09:15", "16:30", "17:00"))

    def test_each_scene_has_its_set_wrapped_synopsis_cast_pages_and_timeline(self):
        first, second = read_il_colpo(ODG)["scenes"]
        self.assertEqual((first["scene_id"], first["int_ext"], first["cast"], first["pages"]), ("12", "EXT", [], "1/8"))
        self.assertEqual((second["scene_id"], second["set"], second["story_day"]), ("13pt1", "SCUOLA/Corridoi", "3"))
        self.assertEqual(second["synopsis"], "A father shows his son the school, and the boy runs off.")
        self.assertEqual((second["cast"], second["pages"]), (["8", "19"], "1 6/8"))
        self.assertEqual((second["start"], second["end"]), ("09:45", "12:00"))

    def test_the_cast_marks_minors_and_special_extras(self):
        cast = {person["id"]: person for person in read_il_colpo(ODG)["cast"]}
        self.assertEqual(set(cast), {"8", "19", "90"})
        self.assertEqual((cast["19"]["role"], cast["19"].get("minor")), ("FIGLIO", True))
        self.assertEqual((cast["90"]["role"], cast["90"]["actor"], cast["90"]["special_extra"]),
                         ("BIDELLA", "Actor Three", True))

    def test_needs_go_to_their_scenes_and_a_wrapped_line_stays_with_its_scenes(self):
        notes = read_il_colpo(ODG)["notes"]
        self.assertEqual(notes["13pt1"]["Props"], "Toy monster; School bags, Phones, Newspapers")
        self.assertEqual(notes["12"]["Props"], "School bags, Phones, Newspapers")

    def test_a_time_like_ore_08_30_is_not_read_as_a_scene(self):
        notes = read_il_colpo(ODG)["notes"]
        self.assertEqual(notes["12"]["Camera"], "DRONE sul set ore 08:30")
        self.assertNotIn("08", notes)

    def test_a_note_with_no_scene_numbers_is_for_every_scene_of_the_day(self):
        notes = read_il_colpo(ODG)["notes"]
        self.assertEqual(notes["12"]["Produzione"], notes["13pt1"]["Produzione"])

    def test_the_next_day_is_read_from_page_two_without_the_crew_phone_list(self):
        advance = read_il_colpo(ODG)["advance"]
        self.assertEqual((advance["day"], advance["date"], advance["call"], advance["wrap"]),
                         (21, "2026-10-26", "10:00", "18:00"))
        self.assertEqual([scene["scene_id"] for scene in advance["scenes"]], ["40"])
        self.assertEqual(advance["notes"]["40"]["Camera"], "HAZE MACHINE")


SHOTS = ["ODG #81 di 89 Mercoledì 9 Dicembre 2026 Settimana #17", "PRECALL MACCHINISTI ELETTRICISTI", "CONVOCAZIONE",
         "15:00", "17:00", "FINE LAVORAZIONE", "01:00",
         "SCENA", "LUCE", "SET/SINOSSI", "DAY", "CAST", "PGS.", "TIMELINE",
         "663 inq.4A", "E", "N", "STAIRS", "A close-up in slow motion", "23", "1, 2, 8, STUNT", "1/8", "19:00", "19:30",
         "663 inq.5", "E", "N", "STAIRS", "The last shot", "23", "1, STUNT", "1/8", "19:30", "19:45",
         "TOT PGS.", "2/8", "CAST", "ID", "RUOLO", "NOME"]


@unittest.skipIf(read_il_colpo is None, "pymupdf not installed")
class ShotByShotTest(unittest.TestCase):
    def setUp(self):
        self.odg = read_il_colpo(SHOTS)

    def test_a_scene_printed_shot_by_shot_keeps_each_shot(self):
        self.assertEqual([s["scene_id"] for s in self.odg["scenes"]], ["663inq4A", "663inq5"])

    def test_stunt_in_the_cast_column_is_not_a_cast_number(self):
        self.assertEqual(self.odg["scenes"][0]["cast"], ["1", "2", "8"])

    def test_the_call_after_a_precall_is_the_second_time(self):
        self.assertEqual(self.odg["call"], "17:00")


if __name__ == "__main__":
    unittest.main()
