"""run.py — the whole morning check, in one go:
    1. download new production emails (fetch_mail.py)
    2. for each new email: an ODG of today or later (+ its sides, from the same email or a later
       one) → proposals/odg-<n>.json; an untouched proposal made without sides is made again
       when its sides arrive
       (propose.py); a PDL (+ scaletta) → a whole review from today on → proposals/pdl-<date>.json
       (propose_pdl.py)
    3. file each ODG email's PDFs as projects/<film>/docs/day-<n>/odg.pdf and sides.pdf, so the
       app can open them offline (📄 buttons on each day), and the sides' lines for 🎙 Cues;
       the other official PDFs (outdated versions, PDLs, scalette, maps) go to docs/archive/ (kept forever)
    4. commit + push the new proposals and documents to the private data repo

Only proposals are written. The film's data changes only when Ana accepts them in the app.

    python pipeline/run.py D:/sound_check_data/projects/la-buona-educazione
    python pipeline/run.py <film folder> --all      (also days already shot, for testing)
    python pipeline/run.py --every-film <data repo>
        every film with an inbox.json (GitHub Actions runs it every 30 minutes, 04–10 and 17–24 Rome:
        the hours are set only in .github/workflows/emails.yml — GitHub often starts a run late,
        and a late run must still read the emails)
"""

import datetime
import json
import os
import re
import signal
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fetch_mail import emails_oldest_first, fetch  # noqa: E402
from mail_packets import is_odg  # noqa: E402
from propose import build_proposal, pick_sides, sides_for_film, NO_SIDES  # noqa: E402
from auto_presets import auto_review  # noqa: E402
from second_unit_days import add_second_unit_days  # noqa: E402
from sound_analysis import missing_analysis  # noqa: E402
from propose_pdl import build_pdl_proposal  # noqa: E402


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def push(repo, tries=4):
    """git push; when Ana's phone saved in the same minute (8 Dec: the push was refused and the run stopped),
    take her commit first (pull --rebase: the robot's files and the app's are different files) and push again."""
    for attempt in range(1, tries + 1):
        try:
            git(repo, "push", "--quiet")
            return
        except subprocess.CalledProcessError:
            if attempt == tries:
                raise
            print(f"push refused (someone saved meanwhile): taking their changes and trying again ({attempt})")
            git(repo, "pull", "--rebase", "--quiet")


def nothing_staged(repo):
    """True when "git add" found no change (git diff --cached --quiet says 0 = no difference)."""
    return subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"]).returncode == 0


@contextmanager
def time_limit(seconds, what):
    """Stop a step that takes too long (a PDF the reader gets stuck on): it raises TimeoutError, the
    robot skips that email and goes on, instead of hanging until GitHub kills the whole run (20 Oct)."""
    def stop(signum, frame):
        raise TimeoutError(f"{what}: still not done after {seconds} s")
    old = signal.signal(signal.SIGALRM, stop)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def write_json(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def all_past(proposal, today):
    """A call sheet that arrives after its day is still wanted while the next day it announces is to come
    (Il colpo ODG #63 of Fri 13 Nov came on the 14th: its day 64, Mon 16 Nov, was lost with it)."""
    return proposal["date"] < today and (proposal.get("next_date") or "") < today


def run(film_folder, include_past=False):
    film = Path(film_folder)
    repo = film.parent.parent
    git(repo, "pull", "--rebase", "--autostash", "--quiet")
    fetch(film)

    today = datetime.date.today().isoformat()
    proposals = film / "proposals"
    # emails already turned into a proposal: by Message-ID (older proposals: by subject)
    known = set()
    for path in proposals.glob("*.json") if proposals.exists() else []:
        source = json.loads(path.read_text(encoding="utf-8"))["source"]
        known.add(source.get("message_id") or source["subject"])

    written = []
    schedule_changed = False  # a new ODG's 2nd unit went into the schedule (second_unit_days.py)
    other_sides, sides_notes, loose_sides = sides_for_film(film)  # by number, or by date ("sides_by": "date")
    for note in loose_sides:
        print(f"sides: {note}")
    for email_folder in emails_oldest_first(film / "_inbox"):
        info = json.loads((email_folder / "email.json").read_text(encoding="utf-8"))
        if info.get("message_id") in known or info["subject"] in known:
            continue
        names = " ".join(info["files"]).upper()
        if "PDL" not in names and not any(is_odg(name) for name in info["files"]):
            continue  # no call sheet here (a map named "…ODG…" is not one: mail_packets.py)
        print(f"reading {email_folder.name}")
        try:
            with time_limit(120, email_folder.name):
                if "PDL" in names:
                    proposal = build_pdl_proposal(film, email_folder)
                else:
                    proposal = build_proposal(film, email_folder, other_sides, sides_notes)
        except TimeoutError as error:
            print(f"WARNING skipped: {error}")
            continue
        if "PDL" not in names and all_past(proposal, today) and not include_past:
            continue
        name = proposal["id"]
        while (proposals / f"{name}.json").exists():  # a corrected ODG with the same number
            name += "-new"
        proposal["id"] = name
        proposal["source"]["message_id"] = info.get("message_id", "")
        write_json(proposals / f"{name}.json", proposal)
        written.append(proposal)
        if "PDL" not in names and proposal["date"] >= today:
            schedule_changed = add_second_unit_days(film, proposal) or schedule_changed
        print(f"proposal {name}: {len(proposal['changes'])} changes, {len(proposal['warnings'])} warnings, "
              f"{len(proposal['checks'])} checks OK")

    written += add_late_sides(film, other_sides, sides_notes)
    documents = file_documents(film, other_sides)
    if documents:
        print(f"documents: {', '.join(documents)}")
    # a notification that fails must never stop the ODG being saved (18 Oct: a bad push contact
    # crashed every run for two days, so ODG #21 never reached the app or the alarms)
    upcoming = [p for p in written if p["id"].startswith("odg") and p["date"] >= today]
    try:
        tell_lavs(film, upcoming)
    except Exception as error:
        print(f"WARNING tell_lavs failed, the emails are saved anyway: {error}")
    if written or documents:  # new papers: the coming work days' scenes with no preset get their first one
        try:
            preset_review = auto_review(film)
            if preset_review:
                written.append(preset_review)
                print(f"proposal {preset_review['id']}: first presets for {len(preset_review['changes'])} scene(s)")
        except Exception as error:
            print(f"WARNING the preset review failed, the emails are saved anyway: {error}")
        try:
            analysed = missing_analysis(film)
            if analysed:
                print(f"sound analysis: {len(analysed)} scene(s)")
        except Exception as error:
            analysed = []
            print(f"WARNING the sound analysis failed, the emails are saved anyway: {error}")
        if analysed:
            git(repo, "add", str(film / "sound"))
    if written or documents:
        if written:
            git(repo, "add", str(proposals))
        if schedule_changed:
            git(repo, "add", str(film / "schedule.json"))
        if documents:
            git(repo, "add", str(film / "docs"), str(film / "lines"),
                *[str(film / name) for name in ("calls.json", "locations.json") if (film / name).exists()])
        titles = ", ".join([p["title"] for p in written] + ([f"{len(documents)} document(s)"] if documents else []))
        # documents already saved by an earlier run are filed again identical: nothing to commit is not an
        # error (18–19 Oct: "git commit" stopped every run with "nothing to commit")
        if nothing_staged(repo):
            print("documents already saved, nothing new")
            return written
        git(repo, "commit", "--quiet", "-m", f"From production emails: {titles}")
        push(repo)
        print("pushed: the app will show them at the next sync")
    else:
        print("nothing new")
    return written


def tell_lavs(film, odgs):
    """A new ODG → "🎙 D18 lavs ready" to the phones with notifications on; a tap opens the app's
    Day 18 share screen (screens/lav-share.js): one button → the mic list image → WhatsApp / Save Image.
    Sent as soon as the ODG lands, before Ana's review (Ana, 12 Oct): the app says when it's a draft."""
    if not odgs or not os.environ.get("VAPID_PRIVATE_KEY") or not any((film / "push").glob("*.json")):
        return
    from send_push import send
    for odg in odgs:
        scenes = " · ".join(odg.get("scene_ids") or [])
        send(film, f"🎙 D{odg['day']:02d} lavs ready", f"Scenes {scenes} — tap to share the mic list (check the draft first)",
             f"./#lavs-{odg['day']}", tag=f"lavs-{odg['day']}", audience="owner")


def add_late_sides(film, other_sides, sides_notes=None):
    """The sides came in a later email than the ODG: make the ODG's proposal again with them,
    but only while Ana hasn't decided anything in it yet."""
    remade = []
    by_message = {}
    for email_folder in emails_oldest_first(film / "_inbox"):
        info = json.loads((email_folder / "email.json").read_text(encoding="utf-8"))
        by_message[info.get("message_id")] = email_folder
    for path in sorted((film / "proposals").glob("odg-*.json")):
        old = json.loads(path.read_text(encoding="utf-8"))
        email_folder = by_message.get(old["source"].get("message_id"))
        untouched = old["status"] == "open" and not old["decisions"]
        missing = any(w.startswith("No sides") for w in old["warnings"])
        if not (untouched and missing and email_folder and old["day"] in other_sides):
            continue
        proposal = build_proposal(film, email_folder, other_sides, sides_notes)
        proposal["id"], proposal["source"]["message_id"] = old["id"], old["source"]["message_id"]
        proposal["title"] += " + sides"
        write_json(path, proposal)
        remade.append(proposal)
        print(f"proposal {old['id']} made again with the sides: {len(proposal['changes'])} changes")
    return remade


def file_documents(film, other_sides):
    """Copy each ODG email's PDFs to docs/day-<n>/ (odg.pdf, sides.pdf, map.pdf and the day's other papers,
    day_documents.py) and the sides' lines to lines/sides/ (only when new or changed)."""
    import shutil
    from cue_lines import write_sides_lines
    from day_documents import day_in_subject, extra_documents
    from odg_reader import odg_reader_for
    read_odg = odg_reader_for(film)  # the film's own reader (settings.json "odg_reader")
    settings = json.loads((film / "settings.json").read_text(encoding="utf-8")) if (film / "settings.json").exists() else {}
    changed = []
    for email_folder in emails_oldest_first(film / "_inbox"):
        odg = next((p for p in email_folder.glob("*.pdf") if is_odg(p.name)), None)  # never the map (mail_packets.py)
        sides = None
        if odg:
            sheet = read_odg(odg)
            if not sheet.get("scenes"):  # nothing read (Il colpo ODG #62): the second reader's scenes, as in the proposal
                from reading_checks import checked_reading
                sheet, _ = checked_reading(sheet, odg, settings)
            day = sheet["number"]
            sides = pick_sides(settings, email_folder, day, other_sides)  # the same choice as the day's proposal
            if sides:  # the lines of the day's scenes, for 🎙 Cues
                scene_ids = [s["scene_id"] for s in sheet["scenes"]]
                changed += [f"Cues of scene {sid} (sides)" for sid in write_sides_lines(film, sides, day, scene_ids)]
        else:  # "R: CONFINE | ODG#27": the day's other papers, sent apart
            email = json.loads((email_folder / "email.json").read_text(encoding="utf-8"))
            day = day_in_subject(email.get("subject"))
            if not day:
                continue
        # the map and every other paper of the day, next to the ODG (day_documents.py); never the transport list
        extras = extra_documents(email_folder, {odg, sides})
        for source, name in [(odg, "odg.pdf"), (sides, "sides.pdf")] + extras:
            if not source:
                continue
            target = film / "docs" / f"day-{day}" / name
            if not target.exists() or target.read_bytes() != source.read_bytes():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                changed.append(f"day {day} {name}")
    changed += file_latest_pdl(film)
    changed += file_archive(film)
    changed += file_crew_calls(film)
    changed += file_locations(film)
    changed += file_scripts(film)
    return changed


def file_scripts(film):
    """New scripts from the production emails → the lines for 🎙 Cues and the PDF (cue_lines.py), by themselves
    (Ana, 3 Nov: "if a new script arrives for ep01 then only that should be replaced"). The film's settings say
    which files are scripts: "scripts": {"match": "LA LISTA"} (a word in the file name). A series ("kind":
    "series") reads the episode from the name ("…_EP1_…") and replaces only that episode; a film replaces its one
    script. The version is the name's "REV.5" + date. The emails go oldest first, so the newest version wins."""
    from cue_lines import write_script_lines
    settings = json.loads((film / "settings.json").read_text(encoding="utf-8")) if (film / "settings.json").exists() else {}
    match = (settings.get("scripts") or {}).get("match", "").upper()
    if not match:
        return []
    series = settings.get("kind") == "series"
    changed = []
    for email_folder in emails_oldest_first(film / "_inbox"):
        for pdf in sorted(email_folder.glob("*.pdf")):
            name = pdf.name.upper()
            if match not in name:
                continue
            episode = re.search(r"EP\.?\s*_?(\d+)", name)
            if series and not episode:
                print(f"script {pdf.name}: no episode in the name, not filed")
                continue
            rev = re.search(r"REV\.?\s*(\d+)", name)
            # "…_REV.5_17_08_2026.pdf": the date with a 4-digit year first (else "5_17_08" would look like a date)
            date = re.search(r"(?<!\d)(\d{1,2})[_.](\d{1,2})[_.](\d{4})(?!\d)", name) \
                or re.search(r"(?<![\d.])(\d{1,2})[_.](\d{1,2})[_.](\d{2})(?!\d)", name)
            version = " ".join(filter(None, [f"REV.{rev.group(1)}" if rev else "", ".".join(date.groups()) if date else ""])) or email_folder.name[:10]
            scenes, files = write_script_lines(film, pdf, version, int(episode.group(1)) if series else None)
            if files:
                changed.append(f"script {'Ep ' + episode.group(1) if series else ''} {version}: {len(files)} scenes".strip())
    return changed


def file_locations(film):
    """Where to drive to on each ODG's date → locations.json { "2026-11-03": { label, text, link } }
    (read_location.py). The Apps Script asks Google Maps for the drive there from the ride's address
    (a private script property, never in the data). Only films whose commute says "travel": "maps"."""
    from odg_reader import odg_reader_for
    from read_location import where_from_pdf
    settings = json.loads((film / "settings.json").read_text(encoding="utf-8")) if (film / "settings.json").exists() else {}
    if (settings.get("commute") or {}).get("travel") != "maps":  # only the films that ask Google Maps (not LBE)
        return []
    read_odg = odg_reader_for(film)
    target = film / "locations.json"
    places = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    for odg in sorted((film / "docs").glob("day-*/odg.pdf")):
        date = read_odg(odg)["date"]
        place = where_from_pdf(odg, settings["commute"].get("drive_to", "")) if date else None
        if place:
            places[date] = place
    if target.exists() and json.loads(target.read_text(encoding="utf-8")) == places:
        return []
    write_json(target, dict(sorted(places.items())))
    return ["where to drive"]


def file_crew_calls(film):
    """Everyone's call on each ODG → calls.json { "2026-10-12": { "Maria Rossi": "08:50", … } }.
    The alarms follow the call of the person Ana rides with (settings "commute" → "ride_with",
    Ana, 11 Oct); the app keeps Ana's own call everywhere else.
    Read from the filed ODGs (docs/day-<n>/odg.pdf, the newest of each day), after file_documents."""
    from odg_reader import odg_reader_for, crew_reader_for
    from read_odg import as_time
    read_odg = odg_reader_for(film)
    read_crew = crew_reader_for(film)  # Il colpo: its own crew table layout (read_crew_il_colpo.py)
    target = film / "calls.json"
    calls = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    for odg in sorted((film / "docs").glob("day-*/odg.pdf")):
        date = read_odg(odg)["date"]
        if not date:
            continue
        crew = {p["name"]: as_time(p["call"]) for p in read_crew(odg) if as_time(p["call"])}
        if crew:
            calls[date] = crew
    if target.exists() and json.loads(target.read_text(encoding="utf-8")) == calls:
        return []
    write_json(target, dict(sorted(calls.items())))
    return ["crew calls"]


def file_latest_pdl(film):
    """The newest PDL email's PDF → docs/pdl.pdf (+ docs/pdl.json: which email), for the app's
    Projects screen. The emails are in the order they were sent, so the last one found wins."""
    import shutil
    latest = None
    for email_folder in emails_oldest_first(film / "_inbox"):
        pdl = next((p for p in email_folder.glob("*.pdf") if "PDL" in p.name.upper()), None)
        if pdl:
            latest = (pdl, json.loads((email_folder / "email.json").read_text(encoding="utf-8")))
    if not latest:
        return []
    pdl, email = latest
    target = film / "docs" / "pdl.pdf"
    if target.exists() and target.read_bytes() == pdl.read_bytes():
        return []
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pdl, target)
    write_json(film / "docs" / "pdl.json", {"subject": email["subject"], "received": email["date"], "file": pdl.name})
    return ["the latest PDL"]


def file_archive(film):
    """Official PDFs NOT already kept as a current copy (docs/day-<n>/odg.pdf, sides.pdf, docs/pdl.pdf):
    outdated or corrected ODGs and sides, older PDLs, scalette, maps… → docs/archive/<received>_<subject>_<id>/
    + email.json (Ana, 12 Oct: "the official docs should always be part of the database of the project,
    even the outdated ones" — "the ODG and the dailies scripts are already there, no need for duplicates").
    The robot re-downloads every email at each run, so a copy replaced in docs/day-<n>/ lands here at
    the next run. The app doesn't download the archive. Nothing here is ever deleted."""
    import shutil
    current = {p.read_bytes() for p in list((film / "docs").glob("day-*/*.pdf")) + [film / "docs" / "pdl.pdf"]
               if p.exists()}
    changed = []
    for email_folder in emails_oldest_first(film / "_inbox"):
        target = film / "docs" / "archive" / email_folder.name
        for source in sorted(email_folder.glob("*.pdf")):
            copy = target / source.name
            if copy.exists() or source.read_bytes() in current:
                continue
            target.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, copy)
            changed.append(f"archive {source.name}")
        if target.exists() and not (target / "email.json").exists():
            shutil.copyfile(email_folder / "email.json", target / "email.json")
    return changed


def undated_days(film):
    """Shooting days in schedule.json with no date. The app paints them as finished and the alarms
    robot answers 'none' for them (18 Oct: day 22 lost its date when ODG #21 was accepted)."""
    path = Path(film) / "schedule.json"
    schedule = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    return sorted({row["day"] for row in schedule if not row.get("date")})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)  # line by line: the GitHub log shows where it is (20 Oct)
    if "--every-film" in sys.argv:
        repo = Path(sys.argv[sys.argv.index("--every-film") + 1])
        films = sorted(p.parent for p in repo.glob("projects/*/inbox.json"))
        for film in films:
            settings_file = film / "settings.json"
            settings = json.loads(settings_file.read_text(encoding="utf-8")) if settings_file.exists() else {}
            if settings.get("finished"):  # a film that wrapped (settings "finished": true): its files stay as they are
                print(f"== {film.name}: finished, not read")
                continue
            print(f"== {film.name}")
            run(film)
    else:
        films = [Path(sys.argv[1])]
        run(sys.argv[1], include_past="--all" in sys.argv)
    # checked after everything is saved: the run then counts as failed, so Ana gets the email
    problems = []
    for film in films:
        days = undated_days(film)
        if days:
            problems.append(f"{film.name}: day {', '.join(str(day) for day in days)} has no date")
    if problems:
        print("SCHEDULE PROBLEM — " + "; ".join(problems))
        sys.exit(1)
