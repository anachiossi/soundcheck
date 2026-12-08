# pipeline/legacy — readers kept, not used

Nothing in here runs. The robot (run.py, propose.py) never imports these files.

- **read_odg_il_colpo.py**: Il colpo's first call-sheet reader (Nov 2026). The template reader
  (`read_odg_table.py`) replaced it as the main reader on 14 Nov; after that it only read every sheet a second
  time ("⚠ Two readers disagree"). Ana, 8 Dec: "Move the backup to a legacy folder and deactivate it. Email
  readings are already quite long. Don't need double work." Its tests are in `tests/legacy/` (not run by the
  test command).

To bring it back, move it into `pipeline/` again, add `"il-colpo": read_odg_il_colpo` to `READERS` in
`odg_reader.py`, and move its tests back to `tests/`.

Il colpo's crew-list reader (`read_crew_il_colpo.py`) and PDL reader (`read_pdl_il_colpo.py`) are separate files and
stay in use.
