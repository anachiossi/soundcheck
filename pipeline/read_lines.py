"""read_lines.py — reads WHO SAYS WHAT in each scene of a screenplay PDF (the day's sides
or the full script), for the app's 🎙 Cues mode.

Layout (LBE script, A4): scene number far left (x ≈ 54) beside the heading (x ≈ 108);
speaker name (x ≈ 240–260); dialogue (x ≈ 180); stage directions in brackets (x ≈ 205–220,
left out: Cues shows only the words); action (x ≈ 108) ends a speech, and is kept as the next line's
"action" (what happens before it: the Dialogue map's beats and who enters or leaves — Ana, 7 Oct).
A speech broken by a page turn ("(CONT'D)", "(MORE)") stays one speech.
Options, OFF unless the film's settings.json turns them on (so one film never changes another):
    "script_reader": { "watermarks": true, "unnumbered_scenes": true }
  • watermarks — text in the same place on most pages (e.g. "Ana Som" on every page of a copy sent
    to one person) is page decoration, never dialogue
  • unnumbered_scenes — a scene heading with no number is a new scene: after 30 → 30A, 30B…
  (both learnt on Vigília, Oct 2026; LBE has neither)
    "script_reader": { "columns": { "heading": [70, 120], "cue": [230, 275] } }
  • columns — where this film's script prints the heading/action and the speaker names, when they are not
    where LBE's are (Confine, 5 Nov: heading x 90, action x 72, names x 234)

    python pipeline/read_lines.py "path/to/script.pdf" [scene ids…]
"""

import json
import re
import sys

import pymupdf as fitz  # the PDF reader (PyMuPDF)
from read_cache import disk_cached

SCENE_X, HEADING_X_DEFAULT, CUE_X_DEFAULT = (40, 70), (95, 120), (235, 275)  # heading from 95: Il colpo's Memo pages (x 99.96, 3 Nov)
DIALOGUE_X, DIRECTION_X = (170, 195), (200, 225)
HEADING_RE = re.compile(r"^(INT|EST|EXT|I/E|E/I|INT/EST|EST/INT)[.\s]", re.I)  # E/I.: Il colpo (3 Nov)
SCENE_ID_RE = re.compile(r"^\d+[A-Za-z]{0,3}$")
CONTINUED_RE = re.compile(r"\((CONT.{0,3}D|SEGUE|CONTINUA)\)", re.I)
CUE_SUFFIX_RE = re.compile(r"(\s*\([^)]*\))+\s*$")  # "PINA(CONT'D)  (CONT'D)": every bracket at the end
NAME_RE = re.compile(r"^[A-ZÀ-Þ][A-ZÀ-Þ'’ .\-]*$")
PAGE_FURNITURE = re.compile(r"^(\d+\.|\(MORE\)|\(CONTINUA\))$", re.I)


def page_lines(path, options=None):
    out = []
    for number, page in enumerate(fitz.open(path)):
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                text = "".join(span["text"] for span in line["spans"]).strip()
                if text and not PAGE_FURNITURE.match(text):
                    out.append((number, round(line["bbox"][1]), line["bbox"][0], text))
    return sorted(without_watermarks(out) if (options or {}).get("watermarks") else out)


def without_watermarks(lines):
    """Leave out text found in the same place (±3 pt) on at least 3 pages and on most of them."""
    pages = len({page for page, *_ in lines})
    where = {}
    for page, y, x, text in lines:
        where.setdefault((text, round(y / 3), round(x / 3)), set()).add(page)
    marks = {key for key, seen in where.items() if len(seen) >= 3 and len(seen) >= pages * 0.6}
    return [line for line in lines if (line[3], round(line[1] / 3), round(line[2] / 3)) not in marks]


def next_letter(scene_id, taken):
    """The id for a heading with no number: '30' → '30A' (or '30B' if 30A exists…)."""
    base = re.match(r"\d+", scene_id).group()
    return next(base + letter for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if base + letter not in taken)


def join_text(parts):
    """Lines of one speech → one text; 'pre-' + 'montato' → 'pre-montato'; a stage direction → new line."""
    text = ""
    for part in parts:
        if part == "\n":
            text = text.rstrip() + "\n"
        elif text.endswith("-") and part[:1].islower():
            text += part
        else:
            text += ("" if not text or text.endswith("\n") else " ") + part
    return text.strip()


@disk_cached("lines")  # the same PDF is never read twice (read_cache.py)
def read_lines(path, wanted=None, options=None):
    """{'2': {'heading': 'INT. CASTELLO, CUCINA. GIORNO', 'lines': [{'name': 'INES', 'text': '…', 'action': '…'}, …],
    'end_action': '…'}}
    action = the action paragraphs printed since the line before (only when there are some);
    end_action = the action printed after the scene's last line (Dialogs → Whole scene, only when there is some)."""
    lines = page_lines(path, options)
    columns = (options or {}).get("columns", {})
    heading_x, cue_x = tuple(columns.get("heading", HEADING_X_DEFAULT)), tuple(columns.get("cue", CUE_X_DEFAULT))
    unnumbered = (options or {}).get("unnumbered_scenes")
    scenes, current, speech = {}, None, None
    action = []  # the action read since the last line, for the next one

    def finish():
        nonlocal speech, action
        if speech and speech["parts"]:
            text = join_text(speech["parts"])
            if text:
                line = {"name": speech["name"], "text": text}
                if speech["action"]:
                    line["action"] = speech["action"]
                scenes[current]["lines"].append(line)
        speech = None

    def finish_scene():
        nonlocal action
        finish()
        ending = re.sub(r"\s+", " ", " ".join(action)).strip()
        if current is not None and ending:
            scenes[current]["end_action"] = ending
        action = []

    for page, y, x, text in lines:
        if SCENE_X[0] <= x <= SCENE_X[1] and SCENE_ID_RE.match(text):
            heading = next((t for p, yy, xx, t in lines if p == page and abs(yy - y) <= 2
                            and heading_x[0] <= xx <= heading_x[1] and HEADING_RE.match(t)), None)
            if heading:
                finish_scene()
                current = text
                scenes.setdefault(current, {"heading": re.sub(r"\s+", " ", heading), "lines": []})
                continue
        if current is None:
            continue
        if unnumbered and heading_x[0] <= x <= heading_x[1] and HEADING_RE.match(text) and not any(
                p == page and abs(yy - y) <= 2 and SCENE_X[0] <= xx <= SCENE_X[1] and SCENE_ID_RE.match(t)
                for p, yy, xx, t in lines):
            finish_scene()  # a heading without a number: a new scene all the same
            current = next_letter(current, scenes)
            scenes[current] = {"heading": re.sub(r"\s+", " ", text), "lines": []}
            continue
        if cue_x[0] <= x <= cue_x[1] and NAME_RE.match(CUE_SUFFIX_RE.sub("", text).strip()):
            name = CUE_SUFFIX_RE.sub("", text).strip()
            if speech and speech["name"] == name and CONTINUED_RE.search(text) and speech["open"]:
                continue  # same speech, carried over a page turn
            finish()
            speech = {"name": name, "parts": [], "open": True, "action": re.sub(r"\s+", " ", " ".join(action)).strip()}
            action = []
        elif speech and DIALOGUE_X[0] <= x <= DIALOGUE_X[1] and re.fullmatch(r"\(.*\)", text):
            if speech["parts"] and speech["parts"][-1] != "\n":
                speech["parts"].append("\n")  # a stage direction in brackets, on the dialogue's margin
        elif speech and DIALOGUE_X[0] <= x <= DIALOGUE_X[1]:
            speech["parts"].append(text)
        elif speech and DIRECTION_X[0] <= x <= DIRECTION_X[1]:
            if speech["parts"] and speech["parts"][-1] != "\n":
                speech["parts"].append("\n")  # the words go on after a stage direction
        elif heading_x[0] <= x <= heading_x[1] and not HEADING_RE.match(text):
            finish()  # action ends the speech
            if not PAGE_FURNITURE.match(text):
                action.append(text)
    finish_scene()
    # scene ids with their letters in capitals, as the ODG and the app write them: Il colpo's stralci print
    # "526a", the ODG "526A" (Ana, 11 Nov: day 61's lettered scenes got no lines)
    scenes = {sid.upper(): scene for sid, scene in scenes.items()}
    if wanted:
        wanted = {str(sid).upper() for sid in wanted}
        scenes = {sid: scene for sid, scene in scenes.items() if sid in wanted}
    return scenes


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(read_lines(sys.argv[1], sys.argv[2:] or None), ensure_ascii=False, indent=1))
