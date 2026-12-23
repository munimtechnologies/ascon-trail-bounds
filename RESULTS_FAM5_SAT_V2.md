# Results fam5-SAT v2 (graded 2026-12-23): calibration failed, no band answered, no verdict

Made with AI agents working in the name of MV2 of Munim, Inc.; no human expert has checked it.
Grades the run pre-registered in ADDENDUM_FAM5_SAT_V2.md (committed 2026-12-15 17:52 UTC, before any band ran).

## Outcome in one line
The question (is 67 the 5-round floor of the one-word record family?) is **still unanswered**. Under the
pre-registration no band can be graded, because two of the three calibration tasks did not finish.
Nothing here says 67 is the floor, and nothing here says it is not.

## What ran
- **Inspiron** (4 cores, Ubuntu, python-sat 1.9.dev27 on Python 3.14.4), started 2026-12-15 17:56 UTC with
  `systemd-run --user -p CPUWeight=100`, `--lanes 3 --task-minutes 240 --minutes 720`, tasks
  BC1 BC2 BC3 B5 B6 B7 B8 B9 B10 B11 B12. Scripts came from this repo's clone (sha256 matched); no edits, no FIXES.md.
- **Blade**: **not run.** At launch its CPU was ~99.6% busy with 12 threads waiting, and six more solver
  lanes would have slowed other work there. Bands B1-4, B13-B20, B21-25, B26-32 and B33-64 never started.

## Results (from the run thread's logged status reports; raw files not yet copied off the Inspiron)

| Task | Pre-registered | Status | Solve time |
|---|---|---|---|
| BC1 (5r <= 67, wt(v)=9) | SAT | **TIMEOUT** | 14400 s limit |
| BC2 (4r <= 41, wt(v)=9) | SAT | SAT, held: 41 active, rounds 14-11-9-7, v = 2000906081020008 | 429.95 s |
| BC3 (5r <= 66, wt(v)=5) | UNSAT | **TIMEOUT** | 14400 s limit |
| B5, B6, B7, B9 (5r <= 66) | (question) | TIMEOUT | 14400 s each |
| B8, B10, B12 (5r <= 66) | (question) | started ~02:00 UTC 12-16; still running at the last report (04:37 UTC); the 720-min run budget ended ~05:56 UTC | final status in summary2.json |
| B11 | (question) | never started (run budget) | none |
| B1-4, B13-B64 | (question) | never started (Blade not run) | none |

The run thread itself stopped at 05:08 UTC on 2026-12-16 on a temporary model suspension (API 403), so it never
copied `run2/` (summary2.json, results2.jsonl, cnf/) to the Dell. Those files should still be on the Inspiron
under `~/mv2-ascon-sat2/run2/`; they will be committed under `data/sat/run2/` once copied, and this note
corrected if they disagree with it.

## Deviations from the pre-registration (stated plainly)
- The addendum named a 120-minute wall limit per band; the run used 240 minutes (more time, not less).
- Only 11 of the 25 tasks were scheduled to start, and fewer than that finished.
- The Inspiron was shared: load average 7.8 to 11 on 4 cores, so the solver got roughly 2.7 cores, not 3.

## What this teaches
1. **BC1 is the telling failure.** A trail with 67 active S-boxes and wt(v)=9 is known to exist (the record),
   yet the solver could not find one in 4 hours with only the weight band fixed. In run 1 (RESULTS_FAM5_SAT_V1.md),
   with the record's v word fixed, both the 67 (SAT) and the 66 (UNSAT, about 30 seconds) came back. Fixing wt(v) alone leaves the instance far too
   open for this solver on this hardware.
2. **BC3 confirms it from the other side.** The exhaustive commit-time tests in this repo already show that
   every member with wt(v)=5 needs at least 67, yet the SAT form of that fact did not close in 4 hours.
   The special-purpose search is much stronger here than the generic CNF.
3. The predicted pattern ("low bands finish fast as UNSAT") was wrong: B5, B6, B7 and B9 all timed out.

## Status of the main question
Unanswered. Settling it would take a stronger encoding (finer cubes, e.g. on the round-1 or round-5 weight as
well as wt(v), or Matsui-style round bounds) and a machine that is not shared. Neither is planned right now.
