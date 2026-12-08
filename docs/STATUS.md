# soundcheck — where things stand (start here)

Last updated: 2026-11-25 · version **v239** · https://anachiossi.github.io/soundcheck/
Read this first in a new session, then `CLAUDE.md` (rules) and `docs/HOW_IT_WORKS.md` (file map).
The film-specific diary (decisions, dates, what Ana said) is private:
`D:\script_read_claude\docs\` → `2026-09-27_soundcheck_plan.md`, `2026-09-29_soundcheck_log.md`,
`2026-09-29_soundcheck_handoff.md`.

## State of things (night of 18 Nov 2026)
The film's own state, and every open item in detail, are in the private repo: `notes/claude-log/2026-11-18_state-of-things.md`.

**The app's menu:** Today (Day · Calendar · Overview · Hours · Alarms) · Film (Script · Scenes · Dialogs · Characters · Paycheck · Settings) ·
Mics (Transmitters · Lavaliers · Preferences · Presets) · IFB (IFB · Crew · IFB kit) · Gear (Truck · Inventory · Batteries · Manuals · Kit).
The film's name opens the list of films; the sliders in the top bar open App settings; banners on every screen show what waits for an answer.

**The robot on each new email:** reads the ODG (two readers, PDF library pinned to 1.27.2.3), knows SPLINTER and SPLIT as the 2nd unit,
puts a new 2nd unit straight in the schedule so the alarm rings, proposes the empty TX and lavs, reviews every scene of the days still
to shoot (never today or earlier), and writes the first sound analysis of new scenes.

**Rules that must hold:**
- A TX or lav already chosen is never changed by the ODG step. Days already shot are never touched.
- A film already filed keeps its files byte for byte: LBE is finished. Only a film with settings `"end_action": true` (Il colpo) files the action after the last speech.
- Scene file names are the production's, in capitals: Windows can't hold `526a.json` and `526A.json` side by side.
- The alarm robot (`pipeline/gmail-trigger.gs`) was NOT changed on 18 Nov after v229: nothing to push to Apps Script.

**Not checked yet:** the first real alarm, morning of 19 Nov (the first since the single calculator, v228). The app on Ana's own iPhone since
v231. A new ODG email through the new robot steps (a run with no new email passed). `tests/sync.mjs` on GitHub. A crew phone since v231.

**Still to do:**
1. Fable's clean-up (`notes/plans/fable-refurbish.md` in the private repo): the Sheets-era tools and `_seed/`, `connectorMismatch`, `subCategories`,
   `startsAsVolume`, `upgradeOutbox`, the 3 merged remote branches, `npm test` also running the Python tests, trim this file.
   Keep the `voices` setting dormant.
2. Sound analysis: lav placement and water warnings, kids on set and Ana's own levels need a person reading each scene.
3. Presets for days 72–88: they come by themselves when the next PDL arrives.
4. Git history rewrite of this public repo: planned, on hold until Ana says (`2026-11-14_history_rewrite_plan.md`, private).

## Latest (8 Dec 2026)
- **One ODG reading only** (Ana: "Email readings are already quite long. Don't need double work."): the second reading
  ("⚠ Two readers disagree") is off for every film; the sums check (pages against the printed total, cast list) stays.
  Il colpo's first reader is kept, unused, in `pipeline/legacy/` (its tests in `tests/legacy/`, not run).
- ODG readers read a scene printed shot by shot ("663 inq.4A" → 663inq4A, Il colpo ODG #81), STUNT in the cast
  column, and the call after a precall.
- Sides named after a 2nd unit the schedule knows ("…_DE FEUDIS.pdf") are never filed for the main unit (day 79).

## Latest (25 Nov 2026)
- v239 **Film → Paycheck** (Ana: "a paycheck page on the app to keep track of weeks and days"): your days (only the 2nd-unit days on
  Il colpo, settings `commute.days`) week by week, each with the payslip that paid it; a day skipped while a later one is paid is
  marked red; the payslips (paid on, days, gross, net), each opening its PDF offline. `src/pay-rules.js`, `src/pay-download.js`,
  `src/screens/paycheck.js`. The payslips live in Ana's PRIVATE repo `soundcheck-pay` (never the data repo: a crew key reads that),
  filed by the email robot (`pipeline/payslips.py`, reader `pipeline/read_payslip.py`, Alfa Software "Buste_dipendente" PDFs) when
  the data repo has the secret `PAY_REPO_TOKEN`. Hidden on crew phones. **Waits for Ana:** make the repo, the robot's key, her
  device key reading it, a Gmail filter forwarding the payslips to the robot's mailbox.

## Latest (18 Nov 2026)
- v238 Gear → Batteries: "I have [n]" for each kind of battery, to type the real count (`countBatteries`); "not counted yet" until then. Whole scene: the
  white card is the same size in both modes (the switch moved into the bottom bar) and each card holds as much text as fits this phone (`cardCapacity`).
- v237 The reader shows the script's "--" as one dash, so it never breaks across two lines.
- v236 **Whole scene reads at one size from one place**: speeches and action lines share `--cue-whole-size` and start at the same spot on
  the panel, with less padding. Just dialog keeps the big centred text. Gear → Batteries counts the 2 IFB transmitters (2 AA, every 4 h) and
  each IFB receiver on the list (2 AA, all day).
- v235 **Dialogs reader: Just dialog · Whole scene** (`src/cues-cards.js`). Whole scene adds the action lines on grey cards,
  divided into whole sentences. The map, timeline and game keep only the speeches. The robot now also files the
  action after a scene's last speech (`end_action`, `pipeline/read_lines.py`).
- v234 Overview: with no sides yet every actor counts as a speaker ("3 speakers ?"); the sides confirm it. Gear → Batteries opens
  with what the next shooting day will use (`src/battery-day.js`). Adriano's kit: 24 NP-BX1 and 50 AA numbered, changed at 3 hours.
- v233 The banners are back on every screen while something waits for an answer (the Messages button and page are gone).
- v232 **Cues is now Dialogs**, under Film after Scenes. **Mics → Presets** is the editable mic rules page. Film → Settings
  has fields instead of a list of facts. Scene pills and the sound bar take the colour of Ana's level, else the suggested one.
- **Every actor has a mic** (settings `presets.wire_silent: "cast"`, Il colpo): actors with a cast number are wired even when
  silent, not extras or special extras (`special_extra` on the character). With no sides, every printed actor counts as speaking.
  `auto_presets.every_scene_review`: every scene still to shoot, one TX and lav per person all day.
- **First sound analysis** (`pipeline/sound_analysis.py`, settings `sound_analysis: true`): flags, the sentence each came from
  and "loud" warnings, from the scripts' action lines and the PDL. Never writes a level, never changes an existing file.
- A new ODG's 2nd unit goes straight into schedule.json on films that work only those days (`pipeline/second_unit_days.py`).
- v231 **Every ODG proposes the missing mics** (`pipeline/day_mics.py`): for the sheet's day and the next one, main unit
  only, the empty TX and lavs from the sides, else the script, and the film's rules. A TX already chosen never changes.
  Ana accepts them in the ODG's proposal (`set_mics`). A sides-only film uses the script only to say who DOES speak.
- v231 **Pages moved**: tap the film's name = open or close films, nothing else. **Film → Settings** replaces the Film rules page. **App settings** (sliders in the top bar): connection, sync, screen,
  Help. **Today → Alarms** replaces Tomorrow, last after Hours, with My call under it (a crew phone: in App settings).
- The ODG readers know **SPLINTER** and **SPLIT** as the 2nd unit. The robot's PDF library is pinned to 1.27.2.3 (2.1 reads
  no tables on Il colpo's ODGs).
- v230 The menu: Today, Film, Mics, IFB, Gear in a top row.
- v229 **The alarm card as a timeline** (Ana liked the sketch; "be very mindful about the lines to look right"): the
  robot's plan read top to bottom, bed → wake alarm → "15 min to go" alarm → leave → car with the ride → on set → call.
  Black dots = the alarms that ring; the days with no alarm said in plain words ("D66–69: no 2nd unit"); one button
  "Set the 2 alarms"; tap the timeline for the alarm page. Same on the Hours card and the alarm page
  (`src/parts/alarm-timeline.js`, rows in `src/alarm-timeline-rules.js`). Every dot is centred on the rail by the CSS
  itself (measured at phone size: 0.01 px).
- v228 **One alarm calculator** (Ana: "multiple alarm calculator systems"): only the robot (`pipeline/gmail-trigger.gs`)
  works out the times. The Hours card and the alarm page show its answer (`planAnswer`, `src/parts/robot-plan.js`), the
  "Next" notification moved into the robot (`checkNextDayPush`); `pipeline/wake_plan.py` and the app's `wakePlan` are gone.
  The shortcut's answer is unchanged. The alarm page is the one place for the rules: Off · Fixed times · Follow the day's
  place. The app needs the robot link pasted once on each phone. See HOW_IT_WORKS → "Alarms: one calculator".

## Before (14–15 Nov 2026)
- Sides check: a call-sheet scene written "616B" or "526Cfine" finds the sides' "616b" / "526c" (before, the
  speakers of lettered scenes were never checked); a sides-only film is warned when a scene of the day is not in
  the day's sides (`pipeline/read_sides.py`, `propose.py`).
- New scenes joining a day that is already wired keep each character's TX of that day (`presets.day_plan`
  `keep_tx`): the same TX all day also across two proposals.
- v226 "ODGs are the truth always" (Ana, 15 Nov): a call sheet that gives a cast number to a character the film
  had with none ("c-lola" → 79) offers ONE change, `number_character`: the character takes the number in its mic
  rows, Cues lines and sound warnings (`src/proposal-rules.js`, `pipeline/compare.py`), never a second character.
- **Il colpo's call sheets are read by the template reader** (data: `"odg_reader": "table"`, with
  `"odg_second_reader": "il-colpo"` = the old reader as the second opinion, `"crew_reader": "il-colpo"`). It reads
  the whole cast list (a table per unit, minors, double roles, special extras), the departments' needs
  (`pipeline/odg_needs.py`, shared), week, day count, rehearsal, scene times. On the 14 filed sheets it equals the
  old reader or reads more (136 DRONE row, #62's scenes, "434 B a fin(ire)" on #51/#52, #64's next-day date, a cast
  member on #52); LBE's 30 and Confine's 2 read as before. `read_odg_il_colpo.py` is kept for the second opinion.
- A character's gender is offered from the actor's first name (`pipeline/name_gender.py`) to films whose lav rule
  goes by gender.
- v225 A film can say its script is not to be used: settings `"lines": "sides_only"` (Il colpo, Ana 14 Nov: "the
  sides are the source of truth"). Cues shows only the sides (a part like 526Cfine reads the sides' 526C; a scene
  the sides print with no dialogue shows none), the 📄 button opens the day's sides PDF at the scene's page
  (`src/cues-rules.js`, `src/script-page.js`), and the robot's presets read only the sides (`presets.lines_found`).
- v224 review fixes: made-up names in the IFB test, sync remembers its own commit's fingerprints, PDF downloads
  remembered every 5 files, a cut file list stops the sync. History rewrite of this public repo: planned, NOT run
  (private plan `2026-11-14_history_rewrite_plan.md`).
- Call-sheet reader driven by a template of words: `pipeline/read_odg_table.py` + `odg_template.py` +
  `pdf_tables.py` (settings `"odg_reader": "table"`, a film adds words with `"odg_template"`). No film uses it as
  its reader yet: it does not read the department notes nor Il colpo's cast list.
- Reading checks on every ODG proposal (`pipeline/reading_checks.py`): sums and counts + the table reader as a
  second opinion; a sheet whose scenes the film's reader could not read takes them from the table reader.
- First presets (`pipeline/first_presets.py`, in `propose_presets.py`): a scene with no preset gets rows from the
  printed cast (call sheets, else PDL) + who has lines (sides, else script), then the day's TX and lav.
  `--print` looks without writing. Il colpo: review for days 65, 67 waits in the app.
- Known: Il colpo's episode-6 script numbers some scenes differently from the PDL (script 631 ≠ schedule 631):
  those script lines are not trusted for who speaks, and Cues shows the wrong lines until the sides arrive.
- The robot runs that review by itself (`pipeline/auto_presets.py`, called by `run.py` when new papers arrive):
  scenes of the coming week's work days with no preset; the same rows are never offered twice, new rows (the
  sides arrived) are.
- Call-sheet proposals: a scene with no preset is ONE "first preset" change with TX and lav
  (`pipeline/odg_presets.py`), no longer one "add …, speaks maybe" per person (ODG #63: 57 changes → 33).
- A call sheet that arrives after its day still gets its proposal while the next day it announces is to come
  (`run.all_past`). One whose next day is past too (#62) gets none: that day's schedule stays as it was.

## Before (5–12 Nov 2026)
- v220 Alarm page (#alarms): live legs from the robot (`commuteLegs` in gmail-trigger.gs, `?legs=`), ⏰ Set alarm now.
  Ana still to do: script property `HOME_FROM`, `bash /d/apps-script/update-links.sh` (links → new version), paste
  the robot link on the page. The robot has one web-app link since 18 Nov (the 4 extras were deleted).
- v221–v223 Documents: sticky ‹ Back bar; script opened from a scene shows "Sc. 208 · Script Ep 2"; pinch zooms
  only the pages (`src/parts/pinch-zoom.js`), not the bar.
- Il colpo ODG reader (`pipeline/read_odg_il_colpo.py`): 2nd unit printed first (#59), "UNITÀ X – orario",
  light+set on one line and "526C pt1" (#61). Proposals odg-59 / odg-61 rebuilt for Ana to review.
- Open: Il colpo TX/lav for 524 · 526 · 526A · 526Cpt1 (Ana to dictate); notes with "UNITA’ X:" in the middle of a
  FABBISOGNI line still glue to the previous unit's text; WhatsApp share-shortcut idea undecided; soundlib = plan only.

## Films
- **La buona educazione** (LBE) — the main film, 30 days, email robot on. Always comes first.
- **Vigília** — short, Italian weekend 3–4 Oct 2026, built by hand (no PDL/ODG):
  `D:\script_read_claude\projects\vigilia\work\build_vigilia.py`. No email robot (no inbox.json).
  Its script reader options are in its own settings.json (`script_reader`: watermarks, unnumbered_scenes).
- **Il colpo** (IC) — series, from ODG #48 (24 Oct 2026), built by hand from that ODG.
  Its ODG layout has its own reader, `pipeline/read_odg_il_colpo.py`, chosen by its settings.json
  `"odg_reader": "il-colpo"` (24 Oct). Main readers untouched: a new film adjusts through its settings only.
  No email robot yet: inbox.json waits for the production's email subject. Crew page (read_crew) not adapted.
  Its PDL layout has its own reader too, `pipeline/read_pdl_il_colpo.py` (`"pdl_reader": "il-colpo"`, 3 Nov),
  which reads the **2nd unit** ("UNITA' DE FEUDIS" lines). Ana is a day player: she works the main unit on
  the days a 2nd unit shoots. No scaletta or full script; sides (STRALCI) per day.
  **Email robot ON** (3 Nov): files come by WhatsApp, Ana forwards them to the soundcheck mailbox;
  inbox.json catches attachments named IC… / …COLPO…. One email may carry many documents: it is split
  into one packet each (`pipeline/mail_packets.py`). Settings: `"main_unit": "ALFIERI"` (the ODG prints
  "UNIT ALFIERI …" / "UNIT DE FEUDIS …": the other one is the 2nd unit) and `"sides_by": "date"`
  (`pipeline/sides_by_date.py`: the day numbers printed on Il colpo's sides are wrong, the dates are right).
  Crew calls (read_crew) still not adapted: calls.json stays empty. The production's weekly overtime sheet
  is in the data repo at docs/templates/hours-sheet.pdf: the model for a future hours sheet.
- Rule (Ana): reader/parser configuration lives in the film's data; never change another film's results.
  Before touching a reader, save LBE's readings and compare after (script + every sides PDF).

## The two repos
| | Where | What |
|---|---|---|
| App (this repo, **public**) | `D:\sound_check` · github.com/anachiossi/soundcheck | PWA on GitHub Pages, no build step; `pipeline/` = Python email robot + script readers |
| Data (**private**) | `D:\sound_check_data` · github.com/anachiossi/soundcheck-data | one folder per film (`projects/<film>/`), JSON = the master copy; `.github/workflows/emails.yml` = the email robot |

Phones/laptop keep their own copy per film (IndexedDB) and sync with GitHub using a per-device
fine-grained key (Contents RW + Actions RW + Variables R on soundcheck-data only).

## What the app does today
**Mics department** (tabs Schedule · Scenes · Cues · Kit · Projects)
- Schedule Day / Week / All film; every scene = slate (#, INT/EXT, time, set, location, pages,
  story day, synopsis, notes) + 🔊 sound bar + mic table (character · TX · lav · speaks).
- Same-day kit (v131, `preset-rules.js` → sameDayKit): Save copies the TX, lav and accessories set for a character to that character's rows in the day's other scenes (an emptied TX doesn't travel; another character holding that TX/lav there is emptied). `settings.presets.lav_rules.not_used` hides lav models from the picker and the generator (LBE: 6061).
- Acc. column (v128, `src/accessories.js`): the Speaks column's label (Speaks ⇄) swaps that column for accessories, per phone;
  rows get optional `acc: [gear ids]`; ✎ picks from Gear straps / pouches / lav furs / covers / foam mounts (character's
  `usual_acc` first); lav-style pills labelled Waist / Ankle / Pouch (`accLabel`); images keep Speaks. Optional everywhere.
- Edit presets anywhere, offline (✎ → picker → Save; warnings: TX/lav twice, "No lav" + lav).
- Kit: characters (preferred TX / lavs), TX, lavs. Images (Export): scene, day, week, all film.
- 📄 ODG / Sides PDFs of every day on the device (read offline).
- 📬 Proposals from production emails (ODG, sides, PDL, crew): accept / reject each change.
  v106: every proposal waits for Ana again, ODGs too (v99's auto-apply rolled back — beta, catch mistakes like "27 fin").
  ⏰ alarms never wait: `nextShootingDay` uses the date/call/wrap of an ODG not yet reviewed (`withWaitingOdgTimes`);
  the Tomorrow card shows "📬 ODG #N waits for your review — the alarms already use its call".
- ✉ badge: when Gmail was last checked; "Check emails now" starts the robot from the phone.
- 🎙 **Cues**: learn a scene's lines full screen (phrases, speaker colours, scroll); ✎ edit / delete /
  add lines on set (`lines/set/`); **Dialogue map** (was Scene Map; colour strip, beats, every line laid out like the script page — name centred, one phrase per row with a tab (v106), a new beat only where someone enters, leaves or dies; cries, laughs, screams, whispers and shots as notes on the line (v111, `movesIn`); no beat headings: before each line, its action in one line like the script ("Lucrezio and Florin are there. Ines enters. Lea screams.") exactly where the sides print it (v115); the strip is a scroll bar with a ▼ where you read (v110),
  ▶ auto-scroll with speed, touch to pause); **Scene Timeline** = a player, full screen: the scene's
  script scrolls like Spotify lyrics (`parts/scene-script.js`, names on a highlight of the character's
  colour), the Pro Tools-style track of speakers is the play bar (cursor, speed, scrub, paced like a
  person speaking — `cues-timeline-rules.js`). Map and Timeline open full screen (`main.js` focus).
- 🟥 **Who's next** (v174–181, Ana 20 Oct; `cues-game-rules.js`, `screens/cues-game.js`): the "Simon" game for
  the order of speakers — teach, quiz, teach one more, quiz (v176). The joystick on each scene in the Cues tab
  (next to Cues · map · timeline), also in the Map and Timeline rows. TEACH: line 1 in its speaker's colour, the
  speaker's button lit (tap the line to go on, no timer since v180); QUIZ: the line's words on grey, no name — tap who says it;
  right → it turns into the speaker's colour and name for a moment, like while learning (v177). v181: each round teaches only the NEW line, then the quiz goes from the start of the beat (less repetitive).
  A mistake says who it was and teaches just that line. Beats as in the map, max 8 lines. Silent.
- 🔍 **Search the lines** (v112, `parts/line-search.js`) in Cues, Dialogue map and Timeline: words and speakers (v116), every match highlighted
  (capitals / accents ignored), "2 / 7" with ↑ ↓ — on set "we start from WORD".
- v153 (Ana, 16 Oct): **read aloud removed** — the app never speaks (a phone talking by accident on set
  is the worst case; hard to set up, poor on other phones). `src/read-aloud.js` and the 🔊 buttons in
  Cues and Timeline are gone; an old `voices` key in settings.json / `voice` in characters.json is ignored.
- v153 (crew sharing step 2, branch only): **crew link** — Projects → Share with crew (Ana) copies a
  `#join=` link per person; opening it connects that phone as crew (name, read only) and downloads the film.
  Crew phones never commit (outbox stays on the phone); no Connect, Share with crew, ✉ badge or ⏱ Hours.
- v153 (crew sharing step 3, branch only): **crew suggestions** — a crew phone's saved changes are sent as
  GitHub issues ("Suggestion from Davide: Gear: + Sandbag", what changed + a JSON block), badge
  "● n proposed"; when Ana closes one ("approved" / "not approved: reason") the phone takes the film's
  version back and logs the answer. A crew phone lists only its own film. Ana's inbox (approve) is step 4.
  Crew hours / wrap alerts (`hours/`, `push/`) stay on the phone, never sent.
- v153 (crew sharing step 4, branch only): **approving crew suggestions** — on Ana's devices a 📬 banner per
  person ("Davide suggests 2 changes") opens the suggestions: ✓ Approve applies them to the current film
  (warns "Changed meanwhile" first, then "Approve anyway") and uploads as a normal save ("— proposed by
  Davide, approved"); ✕ Don't approve takes an optional reason. The answer is written on the issue only
  after the upload; offline it waits. No crew issues (or a key that can't read issues) → app as before.
- v153 (crew sharing step 5, branch only): **crew screens** — crew phones hide Ana's personal parts (wrap
  clock and wrap question, 🔔 wrap alerts, wake plan / alarms, Help → Wrap hours and Alarms, Hours and `#hours`).
  Projects (crew): "My suggestions" with neutral answers, and "Enjoyed soundcheck? Share some feedback" (stars,
  helped, annoyed, text; kept on the phone offline, sent at sync as a `crew-feedback` issue); offered once by
  itself from 3 days before the last shooting day. Ana: "Feedback from the crew" banner + Mark as read; Remove /
  Restore names in Share with crew (their suggestions and feedback are ignored).
- v153 (crew sharing step 6, branch only): **My call + crew hours** — Projects → My call (every device, kept
  on the device): General crew call (default, as before) or Personal call = your name as printed on the call
  sheet, matched in `calls.json` (no capitals/accents/extra spaces); not on that day's sheet → crew call + a
  muted note on Hours. Hours, ⏱ wrap clock, timesheet and the wake plan use it; the Schedule keeps the crew call.
  Crew phones get Hours and the wrap clock back (their OWN hours, phone only): they never download the
  film's `hours/` and `push/` (an old copy is dropped at the next sync) and get "📊 Export my timesheet" (their
  block only). Still hidden on crew: wake plan / alarms, 🔔 wrap alerts, Help → Alarms.
- v154 (branch only, 16 Oct): review fixes — a whole-file suggestion that clashes can't be approved anyway;
  decisions sent only after the save; crew phones don't see production-email proposals; joining with no
  signal waits and retries. Checked in Chromium (owner + crew, phone/iPad/laptop, offline). Kit grid overflow
  and cut lav labels at phone size are older (also on main), still to fix.
- v155 (branch only, 16 Oct): **Kit grid fixed** — nothing runs off a phone screen any more (B1's 🔋 tag sits above
  its model), lav pills show the full "6060 10", long names wrap; wider columns on iPad/laptop (`--kit-col`).
- v156 (branch only, 16 Oct): **notifications per person + robots follow My call** — push files say whose phone
  (`person`, `role`); `send_push.py` audience `owner` (all current alerts, Ana's phones only) / `all`. Ana's
  Personal call is saved as `commute.my_name`; Tomorrow push, bedtime and automatic alarms start from her own
  call (else the general call). Apps Script pasted + ✎ New version on 17 Oct (alarms checked identical before). Python tests in
  `tests/test_*.py`.
- v157 (crew sharing step 8, branch only, 16 Oct): **one private repo per film** — Projects → Film repos (Ana's
  devices): extra repos her ONE key reads (`connection.repos`, checked on Add). The films list reads every repo;
  each downloaded film remembers its repo (`project.source`) and sync, documents, crew suggestions, ✉ robot and
  crew links all use it (`connectionFor` in `src/film-source.js`). Films without a source (LBE today) = the main
  repo, unchanged. Same film id in two repos: both listed with the repo name, the second refused.
  `tools/new-film-repo.mjs` prepares the next film's folder; Apps Script reads the `REPO` script property
  (default soundcheck-data). Setup steps: `docs/CREW_SHARING.md` → "Setting up the next film".
- v158 (review fixes, branch only, 16 Oct): opening another film during a sync stops it quietly (no
  upload, the other film untouched: `src/sync-store.js`); owner/repo compared ignoring capitals; a backup
  file keeps the film's repo; films of the main repo get no `source` (follow the main connection, as
  before v157); "Personal call" with no name yet leaves the robots' `my_name` alone; a failed film-list
  read says "No signal: showing films on this device." instead of "Looking for films…".
- v159 (18 Oct, live): **robots never fail unseen** — after the email robot failed 16–18 Oct (push contact
  refused, ODG #21 never saved, Monday alarm wrong): a failed run emails the production mailbox once per
  breakdown (`pipeline/robot_failed.py`, last step of emails.yml / wrap-alerts.yml); the ✉ badge reads
  "✉ ✗ robot failed"; a notification that fails never stops the ODG save; a schedule day with no date fails
  the run (after saving) and is never painted green. ODG reader: casts wrapped over two lines, tables with no
  "Tot.", crew list with no TROUPE heading (ODG #21 BOZZA); a day's new scenes always carry its date/times.
- v160–166 (18 Oct): lav accessory from the scene (INT/INT-EXT → mini mount, EXT → plush sleeve, lav's colour;
  `lav-acc-rules.js`, settings `presets.lav_accessories`); every TX gets the character's usual strap/pouch (`usual-acc.js`,
  Kit → usual_acc from 27fin); mic table with no "…" (columns as wide as their words, more pages); battery pill
  🕒 time left + empty-battery icon before the time it runs out.
- v171 (19 Oct): **batteries charge by themselves** — the mic table keeps battery numbers (they last
  differently); a battery coming out of a TX (swap or OFF) goes straight to Charging and is offered again as
  ready once its charge time is up (charger/group time, else 3 h), on the first charger of its type with a free
  slot (Gear order = preference; chargers can name a battery type, e.g. NP-50); alkaline AA (no charger) → Empty. No "charging… charged…" taps; Gear → Batteries
  only for being precise. (v170, timer without numbers, undone the same day.)
- v172 (19 Oct): **photo full screen fixed** — opened from a Gear sheet, the photo was cut to the sheet on the
  iPhone and its × hidden (Ana: "getting off an image is buggy"); the viewer is now drawn on the page itself.
- v173 (20 Oct): **battery photos** — Gear → Batteries shows each group's battery photo under its name (the
  group's Gear thing's first photo; tap → all its photos). Kit photos (data, not code): cables show one photo per
  connector end (`gear/connector-<type>.jpg`, 28 types, shared by all cables); branded gear inside the cases shows
  the maker/shop photo first, Ana's photo second.
- v182 (22 Oct): **"Turned on at"** in the battery sheet (Ana: "many times I forget to click ON") — set the time the
  TX really went on (e.g. 10:30 at 12:30) and its countdown starts from then; on a TX already ON, change the time and
  "Save time". A time typed stays the default for 10 min (one tap for each other lav). `battery-rules.js momentAt`
  (a time later than now = yesterday, night shoots), `battery-editing.js switchTx onAt / setOnTime`.
- v187 (22 Oct): a TX **asleep** shows its pill **blue, like frozen time** (Ana) — app.css `--frozen` tokens, also in the
  exported mic image (SLEEP cell blue).
- v188 (22 Oct): **a sleep added afterwards** (Ana: "I always forget to use this") — on a TX awake, "Forgot to tap? It
  slept from 13:00 to 14:00" → Add: its countdown gets that time back (`battery-editing.js sleptTx` = sleep + wake at
  those times). The two times stay for 10 min, so after lunch each lav is one tap. Wake already had its own time box.
- v183 (22 Oct): **TX sleep mode** — in the mic table's battery sheet, Sleep pauses that TX's countdown (pill shows
  the frozen time left + "SLEEP", no flat-at time); Wake goes on from there (the battery's start moves later by the
  time asleep, so its learned runs count only awake time). A time field (default now) lets Ana back-date a tap she
  forgot. Swapping or OFF wakes it first. `tx_sleep` in gear/batteries.json; logic in `src/battery-sleep.js`.
- v184 (22 Oct): **TX model → lav model rule** — settings `lav_rules.lav_for_tx_model` (LBE: TRXLA3.5 → 6061, Ana:
  "don't hide me gear"; 6061 no longer in `not_used`). The lav picker shows "TX 4 (TRXLA3.5) takes a 6061" with
  those lavs first; Save warns "TX 4 (TRXLA3.5) takes a 6061, lav 13 is a 6060" (Save anyway still works).
  `preset-rules.js` lavModelForTx / txLavProblems.
- v185 (22 Oct): **Photo zoom** — pinch zooms only the photo in the photo viewer (drag to move, double-tap back);
  the page itself can no longer pinch-zoom there (a zoomed page stayed zoomed, title and Close off screen, Ana
  "stuck in a photos page"). `src/parts/zoom-image.js`. Not tried on an iPhone yet.
- v186 (22 Oct): the photo viewer's Close (X) is big (56 px target) and taps at once (`touch-action: manipulation`:
  the iPhone no longer waits to see if it's a double-tap zoom). Ana: "the X was painfully hard to work".
- v189 (23 Oct): no more "!" next to a lav when the TX and lav connectors differ (mic tables and the exported
  image). Ana: "Take the '!' on the lavs". `row.connectorMismatch` is still worked out in `model.js`, just not shown.
- v197 (29 Oct, live 1 Nov): **Kits + kit requests.** A fonico's kit lives once in the data repo's
  kits/<kit>/ (Angelo + Davide, Adriano); a film names it (settings "kit") and ticks what is on it (Gear → Kit).
  Requests from the kit website (✏️ / ＋ with photos) arrive as 📬 "<name> · kit website"; Ana tidies and approves.
  Nothing they send deletes. See HOW_IT_WORKS "Kits" and "Kit requests". The kits moved into kits/ on 1 Nov.
- v198 (1 Nov): the kit website now shows a change on the sender's phone at once (live edits). Approving or declining
  leaves a note in the inbox (results/<id>.json: approved / refused) so that phone keeps it or goes back. Requests
  carry their kit's site code: the banner reads "ab · Davide · kit website" (one inbox for every kit).
- v201 (2 Nov): **Close film on this device** (Ana: LBE is over; free the device for Il colpo). Projects → the open
  film → "Close film on this device…" → a question with "Save backup file" (keep it away from GitHub, e.g. Google
  Drive) and "Close <film>". Deletes only this device's copy (data, day PDFs, photos; ~20–30 MB for LBE); never
  calls GitHub, and the film can be downloaded again. Refused while changes wait to upload, conflicts are open, or
  it is syncing. `src/film-close.js`, `deleteProject` in `store/local.js`, tests/film-close.test.js.
- v202 (2 Nov): Projects is simpler: Film repos, Share with crew and Backup files are folded into one closed
  **More** (Ana: rarely needed; she has never shared a film yet).
- v203 (3 Nov): **2nd unit, data side** (step 1 of 3). A schedule row may have `unit: "2nd"` + `unit_name`
  (the name the PDL prints, e.g. the 2nd unit director: shown, never used as the key; Ana: "behind the scenes
  it is 2nd unit"). No unit = main unit, so old films are unchanged. `shootingDays` takes a day's date/call/wrap
  from the MAIN unit and adds `day.second = { unit, name, call, wrap, scenes }`; set_day / set_day_scenes
  change only rows of their own unit; ODG alarm times ignore 2nd unit changes. A PDL proposal lists
  `shared_ids` (a scene shot over several days stays on all of them).
- v204 (3 Nov): **2nd unit on screen** (step 2 of 3). Schedule Day/Week: after the main unit, a violet
  "2nd unit · <name> · hours" banner (or "hours not given") with its chips, scenes and 📷 Export 2nd unit;
  All film: a "2nd unit" line of pills; day pills show a small "2nd"; week/film images draw the 2nd unit too.
  Il colpo filled from PDL 02.11 (days 55–68, checked: pages add up to every day header, two PDF libraries
  agree on all 80 scene numbers, sets/synopses match word for word). No mic rows from that PDL (numbers,
  no names). Next: step 3 "I work on: every day / only days with a 2nd unit".
- v205 (3 Nov): **episodes** (the first series). `src/episodes.js`: settings `"episodes": "from_number"` →
  102 = episode 1 (number ÷ 100); a scene's own `"episode"` in scenes.json wins (253bis is in Ep 5's script).
  Scene numbers stay exactly as the ODG/PDL/sides print them. Scenes page: "Episode 1 · 5 scenes · 5 shot".
  Next (asked, not built): kits per unit (TX/lav/IFB `unit: "2nd"`), after the 1st unit kit is filled.
- v206 (3 Nov): **Schedule → Calendar** (first of Calendar · Day · Week · All film; `src/parts/month-calendar.js`):
  month grids, every shooting day "D56", 2nd-unit days violet "2nd" (Ana's work days on Il colpo), past days
  faded, today ringed; tap → Day view. Follows the schedule (a new PDL moves it).
- v207 (3 Nov): **phone calendar + real travel times** (Apps Script, Ana pastes it: see HOW_IT_WORKS →
  Automatic alarms). Subscribed calendar of the days with a 2nd unit; alarms = next wake within 24 h (night
  shoots), main unit only, `walk_to_ride` + Google Maps drive from the ride's address (script property only)
  to the ODG's crew parking (`locations.json`, `pipeline/read_location.py`). Il colpo commute: ride with a
  colleague, walk 20, get ready 45, at the parking 15 before the call, Google's time only, leave alarm 15 min before
  walking out, rain +15 when the ODG's METEO says rain. Work days also written into the account's Google Calendar.
- v208–v213 (3 Nov, Il colpo): the robot reads the ODG crew table (personal calls, IFB, warnings when the ride's
  call differs: full names only); 74 characters with colours (21 recurring, one-liners brown, voices grey) and
  aliases; preset rules (Adriano's lavs by gender, silent recurring characters wired, main unit only);
  **Film → Settings**: **what kind of project** (Film / TV series, 1 / 2 units, main unit name), **Copy rules from
  another film**; **Mics → Presets**: the mic rules. Scripts per episode (`cue_lines.py --episode N` →
  docs/scripts/epN.pdf); the robot files new scripts by itself (settings `"scripts": {"match": "LA LISTA"}`; a
  series replaces only that episode); 📄 on each scene opens the official script at its page. Film aliases in
  film.json (`"aliases": ["LA LISTA"]`).
- v190 (23 Oct): exported mic-list images (Ana). **Sound assistants**: a SPEAKS column (YES/NO, as the mixer's) and
  each accessory as a small pill in its own colour (Ankle black, Plush sleeve beige…), stacked when a row has several.
  **Sound mixer**: the TX pill shows its model under the number (4 / TRXLA3.5) and is wider, the lav pill narrower.
- v191 (23 Oct): **Position in the costume's colour** (Ana). A row may carry `position_color: 'navy'` (names in
  accessories.js `COSTUME_COLOURS`); the editor has a round colour button next to the Position text, the table's
  Position pill and the assistants' image take that colour. In the image the position breaks onto two lines.
- v196 (25 Oct): **Power draw: one battery group per line** (Ana: why "seen" next to "label"?). "Label" = the
  battery's label Wh ÷ the device's watts (ideal); "seen" = the run time Ana measured on set (group `models`), now
  bold on its own battery's line, no longer lost in one long sentence.
- v194 (25 Oct): **photo full screen shows the photo again** (Ana: the battery's thumbnail showed, but tapping it said
  "No signal: this photo isn't on the phone yet"). The viewer drew its contents from a plain effect, so the photos'
  loading steps never started; now a layout effect (`parts/photo-viewer.js` OnTop). Reproduced and checked in a browser.
- v193 (23 Oct): **no more −15% on a battery for a long scene** (Ana: "a bit too strict… at 14h it didn't need a
  change"). The TRXLA3.5s on AA NiMH were 3:30 − 15% = 2:59; now 3:30 (2.28 Wh × 2 ÷ 1.3 W).
- v196 (26 Oct): **each lav's own photo and serial** (Ana: "use these as photos for the lavs… add the serial
  number"). `gear/photos.json` gets `lav_ids: { '9': [photo] }` — a lav shows its own photo first, then its
  model's; lavs get a `serial` (Kit → Lavaliers shows "#H247386"). The gear book doesn't read `lav_ids`, so no
  serials reach it. LBE: 20 lavs photographed and numbered.
- v195 (25 Oct): **help guides on a cart's page** (Ana: "create help guides in the mixer page"). A manual in
  `gear/manuals.json` may name the carts / cases it belongs to (`items: ["g88"]`); opening that cart in Gear →
  Inventory shows them as 📄 buttons under its name (Il colpo: Scorpio + CL-16, wireless control, ARX8, ADX5D…).
- v192 (23 Oct): costume colour **magenta** (#a21caf) added — Helen's dress, "more magenta, almost purple" (Ana).
- v167 (18 Oct): **Costume column** — `costumes.json` (film data) says which costume change (ch.N) each character
  wears in each scene; none to 3 photos per change (front, back, detail) in the film's own private photos repo
  (`anachiossi/la-buona-educazione-photos`, 1600 px + thumbs). Phones keep all thumbs + full photos of the next
  3 days (`photos.js`); tap → full-screen viewer (`parts/photo-viewer.js`). Weeks 1–3 extracted from the
  costume department's PDFs (`D:\script_read_claude\projects\la-buona-educazione\work\costumes`). Next: weeks 4–6,
  adding/changing photos and changes from the app, the Lavaliers continuity file.
- v168–169 (19 Oct): **Kit photos** — the makers' official product photos (Ana: like the manuals, better than our own
  shots of tiny things) in a private repo shared by every film, `anachiossi/soundcheck-kit-photos` (gear/ 1600 px +
  thumbs 480 px). The film's `gear/photos.json` says which photo shows which Gear thing, lav model (brand + model)
  and TX model, with the page it came from (`gear-photos.js`). In the mic table (not the editor) tap a TX, lav or
  accessory pill → its photo full screen; a Gear thing's sheet shows its photo. Phones keep every thumb + the full
  photos of the next 3 days' mic lists. `photos.js` downloads both photo repos (costumes + kit) after each sync.
  Batch 1 (30 photos): mini mounts, plush sleeves, stickies, tape, foamies, straps (Ursa, Viviana), DPA lavs, Sanken
  COS-11D, Zaxcom ZMT4 / ZMT4-HM / ZMT3 / TRXLA3. Batch 2 (42): Zaxcom recorders/receivers/NP-50, Schoeps, Ambient
  Lockits/Slate, Cinela Piano/Pianissimo/COSI, Viviana, Bubblebee, Hollyland, beyerdynamic M 201, Speakeasy, Sanken
  CUB-01; every single lav/TX item shows its model's photo → 115 Gear items with a photo (8.4 MB repo).
  Left (no maker's page online, or brand/model unknown): Rycote lyres, Sennheiser G3/2000, Audioroot, Manfrotto,
  pouches, cases/boxes, cables, batteries/chargers — Ana's own photos or a dealer's, her call.
  Robot (same days): newest email wins (exact sent time), "nothing to commit" is not a failure, backup cron 5/day.
- Cues is Speak Screen friendly (v62–63, iPhone's own Siri reading, started only by a two-finger swipe):
  only the dialogue is readable (the rest aria-hidden), "Prince John." before each line, and the
  following lines are there invisibly (.sr-only) so Speak Screen reads to the end of the scene.
- Cues text priority (`cues-rules.js`): on-set edit (`lines/set/`) → newest sides → script;
  a newer paper after an edit is flagged, never overwrites it.
- Scenes tab: scenes already shot are dark grey (v114, `doneScenes`: every day they're on is over) — the film's progress.
- Schedule: finished days green, opens on today; conflicts badge opens a Keep mine / Use the other list.
- 🔊 **Sound breakdown** per scene (`sound/<scene>.json`): dificultômetro level MOS · AMB · EASY ·
  MEDIUM · HARD (Ana's colours), flags with emojis (💧 😱 🍝 💥 🎵 🚗 👥 👶 🐾), notes, lav warnings per
  character (🚫 no lav, 📍 placement, 💧 water, 😱 loud). Every scene-number pill (`ScenePill`) is
  tinted by the level — except the slate's #number and the images, which stay plain black.

Look: neutral (black selected, grey page; colour only for information). Dark screen:
Projects → Screen: Auto / Light / Dark (`src/theme.js`); Cues at night = dark with the speaker's
colour as a frame.

**IFB department** (switch Mics | IFB): one IFB list for the film (OUT / ✓ back), crew with
Call / WhatsApp / 🚨 emergency order, IFB kit; new crew from each ODG proposed next to their role.
IFB list editor: ↑ moves a row up (v59), like the mics editor.

**Gear department** (tabs Truck · Inventory · Manuals · Projects), per film in `gear/` (v95 redesign,
Ana's mockup "Gear inventory redesign", 2 Oct):
- Truck: the loading checklist — every volume numbered 1, 2, 3… (×3 = '28–30'), tap a row to tick,
  "10 / 34 volumes loaded · 24 to go", category headers with counts; History of in / out / changes.
- Inventory: search + one tree (carts and cases open ▸; loose things after them A–Z, no fold (v96));
  searching shows the matches inside the cases they are in; ticks only in ☑ Check mode;
  press, hold and drag a square or name into a case (v97, `parts/gear-drag.js`, `.shots/gear-drag.mjs`);
  a case's sheet lists its cases first with ↑ to reorder them (v108, `moveUpAmongCases`), then the loose things A–Z.
  v127 (Ana's pick from the study canvas "Gear inventory — UI study"): Inventory browses ONE case at a time, like
  Files / Finder — path on top (Gear › Maverick › Lav Acessories #2), ‹ back, ✎ edits the open case; its cases (case icon
  in their colour, count, ›), then ITEMS on paper grouped by type with short names (`itemGroups`, `shortName`; one-thing
  types go to OTHER); search lists every match with its path. State `gearPath`. Truck / sheet: dots (`Tinted`).
- Objects: name, brand, type, qty, colour, nicknames, inside, volume, note + **details** (own fields;
  the type offers the fields others of that type use — `fieldsOfType`). Rules in `src/gear-rules.js`.
- Rough counts (v152, Ana 15 Oct, RF Spare case): `qty_about: true` shows ×~15 everywhere (`quantityText`);
  tick "About that many" in the object's sheet. For repair cases full of cables / connectors nobody counts.
- Manuals by brand (`docs/manuals/<brand>/`, `gear/manuals.json`). Hours / timesheet live in Projects.
- **Gear to check (TODO)**: `D:\sound_check_data\projects\<film>\docs\gear-todo.md` (data repo, private) — every "?" in
  the gear list, grouped by case; remake with `python tools/gear_todo.py projects/<film>` (data repo). See its README.
- LBE gear = Angelo Bonanni's kit, dictated by Ana from photos and written by Claude in the data
  (`.shots/lbe-*.mjs`): Inf. Mic's, Maverick → Lav Acessories #1 (TX, lavs, …) and #2 (straps, pouches) done.
  Next: Maverick crates 3–4, Furs / Various / Lectro boxes, the other carts and cases.

## Email robot (runs in the cloud, no laptop needed)
Gmail (the production mailbox) ← production forwards → **Apps Script trigger every 10 min**
(`pipeline/gmail-trigger.gs`, installed in that Google account) → starts GitHub Actions
`emails.yml` in soundcheck-data → `pipeline/run.py`: downloads ODG/sides/PDL by IMAP, writes
proposals + PDFs + Cues lines, commits. Backup: GitHub cron every 30 min (unreliable on its own).
The trigger reports each check to the GitHub variable `LAST_GMAIL_CHECK` (the ✉ badge).

## Checks before every release
1. `npm test` (logic + `syntax.test.js`: every app file must parse — a broken file = blank app).
2. `npm run serve` + `node tests/screens.mjs .shots/<film>.soundcheck.json` (phone/iPad/laptop + offline).
3. For sync changes: reset branch `sync-test` to main, then
   `GH_TOKEN=$(gh auth token) SC_BRANCH=sync-test node tests/sync.mjs` (real GitHub, two devices).
4. Bump `VERSION` in `sw.js` (and add new files to `FILES`); push; wait until
   `https://anachiossi.github.io/soundcheck/sw.js` shows the new version.

## Gotchas learned the hard way
- Editing JS from a bash heredoc turns `'\n'` into a real line break → write files with the Write/Edit
  tools or a `.py` file, never inline escapes in a heredoc.
- GitHub's scheduled workflows start late or not at all → the Gmail trigger is the real clock.
- Production sometimes sends the sides in a separate reply email → `sides_by_day` matches them by day.
- A `cat >>` without a heredoc waits for input forever (a stuck command).
- `gh` lives at `C:\Program Files\GitHub CLI\gh.exe` (not on the bash PATH).

## Plan (agreed 2026-09-29) → `docs/DESIGN_new_film.md`
Done: LBE `settings.json` + preset generator/checker (`pipeline/presets.py`, `propose_presets.py`;
first review sent 29 Sep for days 8–30). Next: kit import/export → new-film intake rehearsed on a mock
film before November.

## Open / next (none started)
- Ana to answer: remove misread crew "Antonio Arte Astrid Ardenti"? keep new crew for review instead of auto-apply?
  warn when an ODG date and weekday don't match (ODG #13 "Giovedì 7")? TX 21 / B1–B3 / 4060… exist?
- Questions left to Ana: should the sound bar's level chip also be plain? should the lav-picker
  warning be quieter too?
- Analyzer for a NEW film writing schedule.json / scenes.json / sound/ directly (today: one-off
  scripts in `D:\script_read_claude\projects\<film>\work\`).
- Scene order comes from the ODG only (sides are used for speakers). Day 5 ODG said 23·4, sides and
  app 4·23 — asked Ana which wins when they differ; no answer yet.
- ODG reader: a location can swallow the next column ("PIANO NOBILE (2°) STAND BY:").
- GitHub Actions: checkout@v4 / setup-python@v5 warn about Node 20 (harmless for now).
