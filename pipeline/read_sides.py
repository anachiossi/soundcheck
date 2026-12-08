"""read_sides.py — reads the day's sides (STRALCI: the script pages of the day's scenes)
and finds WHO SPEAKS in each scene.

Screenplay layout (LBE script, A4): the scene number sits on the far left (x ≈ 54) next to
the heading "INT. CASTELLO, CUCINA. GIORNO" (x ≈ 108); speaker names ("cues") are in
capitals in their own column (x ≈ 240–260), dialogue under them (x ≈ 180).
Pages often start or end with a piece of another day's scene: only the scene numbers
asked for are kept.

    python pipeline/read_sides.py "path/to/LBE - STRALCI DAY #6.pdf" 2
"""

import json
import re
import sys

import pymupdf as fitz  # the PDF reader (PyMuPDF)
from read_cache import disk_cached

SCENE_X = (40, 70)      # scene number column
HEADING_X = (95, 120)   # INT./EST. heading column (Il colpo's Memo pages: x 99.96, 3 Nov)
CUE_X = (235, 275)      # speaker names
HEADING_RE = re.compile(r"^(INT|EST|EXT|I/E|E/I|INT/EST|EST/INT)[.\s]", re.I)  # E/I.: Il colpo (3 Nov)
SCENE_ID_RE = re.compile(r"^\d+[A-Za-z]{0,3}$")
CUE_SUFFIX_RE = re.compile(r"\s*\((CONT.{0,3}D|V\.?O\.?|O\.?S\.?|F\.?C\.?|OFF|O\.?C\.?)\.?\)\s*$", re.I)
NAME_RE = re.compile(r"^[A-ZÀ-Þ][A-ZÀ-Þ'’ .\-]*$")
NOT_SPEAKERS = {"FINE", "STACCO", "DISSOLVENZA", "CONTINUA", "INTERCUT"}


def page_lines(path):
    """(page, y, x, text) for every text line, top to bottom."""
    out = []
    for number, page in enumerate(fitz.open(path)):
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                text = "".join(span["text"] for span in line["spans"]).strip()
                if text:
                    out.append((number, round(line["bbox"][1]), line["bbox"][0], text))
    return sorted(out)


@disk_cached("sides")  # the same PDF is never read twice (read_cache.py)
def read_sides(path, wanted_scenes=None, options=None, whole_scene=False):
    """{'2': {'speakers': ['INES', 'PRINCE JOHN', …], 'heading': 'INT. CASTELLO, CUCINA. GIORNO'}}
    options: the film's "script_reader" settings; "columns" moves the heading and name columns (read_lines.py)."""
    lines = page_lines(path)
    columns = (options or {}).get("columns", {})
    heading_x, cue_x = columns.get("heading", HEADING_X), columns.get("cue", CUE_X)
    scenes, current = {}, None
    for i, (page, y, x, text) in enumerate(lines):
        # A scene starts where a number (left) and an INT./EST. heading share the same line.
        if SCENE_X[0] <= x <= SCENE_X[1] and SCENE_ID_RE.match(text):
            heading = next((t for p, yy, xx, t in lines
                            if p == page and abs(yy - y) <= 2 and heading_x[0] <= xx <= heading_x[1]
                            and HEADING_RE.match(t)), None)
            if heading:
                current = text
                scenes.setdefault(current, {"heading": re.sub(r"\s+", " ", heading), "speakers": []})
                continue
        if current and cue_x[0] <= x <= cue_x[1]:
            name = CUE_SUFFIX_RE.sub("", text).strip()
            if NAME_RE.match(name) and name not in NOT_SPEAKERS and len(name) <= 30:
                if name not in scenes[current]["speakers"]:
                    scenes[current]["speakers"].append(name)
    if wanted_scenes:
        scenes = for_call_sheet_scenes(scenes, wanted_scenes, whole_scene)
    return scenes


def for_call_sheet_scenes(scenes, wanted_scenes, whole_scene=False):
    """The sides' scenes under the numbers the call sheet uses. The call sheet splits a scene the sides print
    whole: "526Cfine" and "526Cpt1" are the sides' "526C" (and the sides may print "526c"). A scene the sides
    don't print is left out.
    whole_scene (a film that reads only the sides): "102fine" also reads the sides' whole scene "102"; other
    films leave such a part unchecked, as before."""
    by_plain = {scene_id.upper(): data for scene_id, data in scenes.items()}
    found = {}
    for wanted in wanted_scenes:
        part = re.match(r"\d+[A-Z]*", str(wanted))
        lettered = part and not part.group().isdigit()  # "526C", not "102"
        data = by_plain.get(str(wanted).upper()) or ((lettered or whole_scene) and part and by_plain.get(part.group()))
        if data:
            found[wanted] = data
    return found


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(read_sides(sys.argv[1], sys.argv[2:] or None), ensure_ascii=False, indent=1))
