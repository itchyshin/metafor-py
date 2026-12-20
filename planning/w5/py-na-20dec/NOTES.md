# py-na-20dec: NA print case set aside as an intended difference from R (20 December 2026)

Owner ruling of 20 December 2026: "Set it aside". Base `py-p100-merge-20dec` (d21a607e). Ref `py-p100-merge2-20dec`. No source change (docs-port only), no push, no publish.

- Case `NA/na/print:as_character` (group `rcont_na_fresh`): R prints `NA`, the package prints `NaN` (ruling of 13 December 2026, b466f04c). Wired as its own kind, "intended difference from R", not R1 or R2.
- New: `docs-port/naintended.py` (guard, page texts), `setaside_intended_20dec.json`, `check_na.py`, `na_pins_20dec.json`, `records/setaside-evidence-na/`. Edited: `gen.py`, `check.py`.
- The record classes the case "port bug"; the pages print "intended difference from R" in that one gap sentence (record unedited). The p100 note on the NA page ("No rule sets this case aside") is no longer printed. `check_na.py` answers the four claims of the pinned `check_p100.py` that describe the earlier state, only when its own tests pass.
- Build (`py-merge-p100-20dec/scripts/build.sh`): fresh_records, gen, sphinx -W, check.py all exit 0; 297 of 297 Measured; claim problems 0; broken internal links 0; NA controls 8 of 8.
- Removal control: with `setaside_intended_20dec.json` moved away, check.py exits 1 (9 claim problems, NA reads Partly).
- Not run: test suite (no package source changed); the record and the group row keep their own label (Partly).
- Reviewer fix: the "Measured, K cases set aside" definition on the Reference index (and the other label key) now also names the intended difference. Ref `py-p100-merge3-20dec`.
