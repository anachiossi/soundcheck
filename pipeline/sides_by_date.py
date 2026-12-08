"""sides_by_date.py — finds which shooting day a STRALCI (sides) PDF belongs to by its DATE and its SCENES,
never by the number in its name. For films whose settings say "sides_by": "date" (Il colpo).

Why (Ana, 3 Nov, Il colpo's first files): the numbers are not reliable, the dates are —
    "IC - Stralci_54_02.11.26.pdf"   stamp inside "day#53_Lun_02.11"  → day 54 (the stamp's number is wrong)
    "IC - Stralci_53_03.10.26.pdf"   stamp inside "day#55_Mar_03.11"  → day 55 (03.10 in the name is a typo)
The day is the ODG whose date is the stamp's date (else the name's date) AND whose scenes are in the sides.
No such ODG → the ODG sharing the most scenes, said in a note; none at all → not filed, said in a note.
Several sides for one day: the newest email wins; in the same email, the one whose name has that day.

    sides_and_notes(film_folder) → ({day: sides PDF}, {day: [notes for that day's proposal]}, [notes for no day])
Used by: run.py, propose.py
"""

import json
import re
from pathlib import Path

from fetch_mail import emails_oldest_first
from mail_packets import is_odg
from reading_checks import checked_reading
from odg_reader import odg_reader_for
from read_sides import read_sides
from read_cache import disk_cached

STAMP_RE = re.compile(r"day\s*#\s*(\d+)_\w+_(\d{1,2})\.(\d{1,2})", re.I)   # "day#55_Mar_03.11"
NAME_DATE_RE = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{2,4})")                # "_03.11.26"


def scene_and_base(scene_id):
    """A call sheet's scene, as the sides may print it: '663inq4A' → {'663INQ4A', '663'} · '271pt1' → {'271PT1', '271'}
    · '526Cfine' → {'526CFINE', '526C', '526'}. The sides print the scene (663, 271, 526C), the call sheet its shots
    and parts (Ana, 8 Dec, ODG #81: the sides "Stralci#81" were never filed, and Cues had no lines for 663)."""
    scene = str(scene_id).upper()
    forms = {scene}
    base = re.match(r"\d+", scene)
    if base:
        forms.add(base.group(0))
        lettered = re.match(r"\d+[A-Z](?=[A-Z]{2,}|$)", scene)   # 526CFINE → 526C · 624APT → 624A (a letter, then a word)
        if lettered:
            forms.add(lettered.group(0))
    return forms


def odg_days(inbox, read_odg, settings=None):
    """{day: {"date": '2026-11-03', "scenes": {'604', …}}} from every ODG in the inbox (a newer email wins).
    The reading is checked like the proposal's (reading_checks.py): when the film's reader finds no scene, the second
    reader's are used (16 Nov: Il colpo's reader read none since ODG #62, so no stralci was ever filed)."""
    days = {}
    for email_folder in emails_oldest_first(inbox):
        for pdf in email_folder.glob("*.pdf"):
            if is_odg(pdf.name):  # never the map (mail_packets.py)
                odg = read_odg(pdf)
                if not odg.get("scenes"):
                    odg, _ = checked_reading(odg, pdf, settings or {})
                if not odg.get("number") or not odg.get("date"):
                    continue  # an ODG whose day or date could not be read can't place sides (16 Nov: it crashed the robot)
                scenes = set().union(*[scene_and_base(s["scene_id"]) for s in odg["scenes"]]) if odg["scenes"] else set()
                days[odg["number"]] = {"date": odg["date"], "scenes": scenes}
    return days


@disk_cached("sides-stamp")  # the same PDF is never read twice (read_cache.py)
def stamp_of(pdf):
    """(number, 'MM-DD') printed inside the sides, or (None, None)."""
    import pymupdf as fitz
    text = "\n".join(page.get_text() for page in fitz.open(pdf))
    match = STAMP_RE.search(text)
    return (int(match.group(1)), f"{int(match.group(3)):02d}-{int(match.group(2)):02d}") if match else (None, None)


def name_date(pdf):
    match = NAME_DATE_RE.search(pdf.name)
    return f"{int(match.group(2)):02d}-{int(match.group(1)):02d}" if match else None


def day_of(pdf, days):
    """(day or None, note or None) for one sides PDF."""
    scenes = {str(scene).upper() for scene in read_sides(pdf)}   # the stralci print "617b", the ODG "617B"
    stamp_number, stamp_date = stamp_of(pdf)
    named = re.search(r"STRALCI\D{0,3}(\d+)", pdf.name, re.I)
    for when, what in ((stamp_date, "the date printed inside"), (name_date(pdf), "the date in its name")):
        if not when:
            continue
        for day, odg in days.items():
            if odg["date"].endswith(when) and scenes & odg["scenes"]:
                printed = {int(named.group(1)) if named else None, stamp_number} - {None, day}
                note = (f"{pdf.name}: filed as day {day}'s sides ({what}, {odg['date']}, and its scenes); "
                        f"the number {', '.join(map(str, sorted(printed)))} printed on it is not that day."
                        if printed else None)
                return day, note
    best = sorted(((len(scenes & odg["scenes"]), day) for day, odg in days.items()), reverse=True)
    if best and best[0][0] and (len(best) == 1 or best[1][0] < best[0][0]):
        day = best[0][1]
        return day, f"{pdf.name}: its date matches no ODG; filed as day {day}'s sides by its scenes."
    return None, f"{pdf.name}: not filed — no ODG has its date and its scenes ({', '.join(sorted(scenes)) or 'none read'})."


def other_unit_names(film_folder):
    """The 2nd units' names the schedule knows, in capitals ('DE FEUDIS', 'SPLINTER'): sides named after one of them
    are never the main unit's."""
    schedule_file = Path(film_folder) / "schedule.json"
    if not schedule_file.exists():
        return set()
    rows = json.loads(schedule_file.read_text(encoding="utf-8"))
    names = {str(row.get("unit_name") or "").upper() for row in rows if row.get("unit") == "2nd"}
    return {re.sub(r"[^A-Z ]", " ", name).strip() for name in names if name.strip()}


def main_unit_choice(new_name, old_name, main_unit):
    """'new', 'old' or None when two sides of the same email claim the same day: the one whose name has the
    main unit's name wins (7 Dec, ODG #79: "…_ALFIERI.pdf" and "…_DE FEUDIS.pdf", without the word "UNITÀ",
    and De Feudis' sides were filed for Ana's unit). None = the names don't say, the other rules decide."""
    if not main_unit:
        return None
    new_is_main = main_unit.upper() in new_name.upper()
    old_is_main = main_unit.upper() in old_name.upper()
    if new_is_main == old_is_main:
        return None
    return "new" if new_is_main else "old"


def sides_and_notes(film_folder):
    film_folder = Path(film_folder)
    inbox = film_folder / "_inbox"
    settings_file = film_folder / "settings.json"
    settings = json.loads(settings_file.read_text(encoding="utf-8")) if settings_file.exists() else {}
    days = odg_days(inbox, odg_reader_for(film_folder), settings)
    main_unit = settings.get("main_unit", "")
    found, notes, loose = {}, {}, []
    for email_folder in emails_oldest_first(inbox):
        info = json.loads((email_folder / "email.json").read_text(encoding="utf-8"))
        email_id = (info.get("message_id") or email_folder.name).split("#")[0]  # packets of one email: one id
        for pdf in sorted(email_folder.glob("*.pdf")):
            if "STRALCI" not in pdf.name.upper():
                continue
            # a two-unit day sends two stralci with the same date (ODG #56: "…UNITÀ ALFIERI", "…UNITÀ DE FEUDIS"):
            # the other unit's are never the main unit's sides
            name = re.sub(r"[^A-Z ]", " ", pdf.name.upper())
            # …or only the other unit's name, with no "UNITÀ" (7 Dec, ODG #79: "…_DE FEUDIS.pdf"): any 2nd-unit
            # name the schedule knows, even when those sides come in an email of their own
            other_unit = any(other in name for other in other_unit_names(film_folder))
            if main_unit and (re.search(r"\bUNIT", name) or other_unit) and main_unit.upper() not in name:
                loose.append(f"{pdf.name}: the other unit's sides, not used for the main unit.")
                continue
            day, note = day_of(pdf, days)
            if day is None:
                loose.append(note)
                continue
            named_here = re.search(rf"STRALCI\D{{0,3}}{day}(?!\d)", pdf.name, re.I)
            same_email = day in found and found[day][1] == email_id
            unit_says = main_unit_choice(pdf.name, found[day][0].name, main_unit) if same_email else None
            if unit_says == "old":
                loose.append(f"{pdf.name}: the other unit's sides, not used for the main unit.")
                continue
            if unit_says == "new":
                loose.append(f"{found[day][0].name}: the other unit's sides, not used for the main unit.")
            elif same_email and found[day][2] and not named_here:
                # same email, and the sides already found carry this day's own number: they stay
                loose.append(f"{pdf.name}: also day {day}'s sides; {found[day][0].name} is used.")
                continue
            elif same_email:
                loose.append(f"{found[day][0].name}: also day {day}'s sides; {pdf.name} is used.")
            found[day] = (pdf, email_id, bool(named_here))
            if note:
                notes.setdefault(day, []).append(note)
    for day in list(notes):  # a note about sides that lost to better ones is not about the filed sides
        notes[day] = [n for n in notes[day] if n.startswith(found[day][0].name)] if day in found else []
    return {day: pdf for day, (pdf, _, _) in found.items()}, notes, loose


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    sides, notes, loose = sides_and_notes(sys.argv[1])
    print(json.dumps({"sides": {d: p.name for d, p in sides.items()}, "notes": notes, "not filed": loose},
                     ensure_ascii=False, indent=1))
