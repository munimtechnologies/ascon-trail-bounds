# Results: fam5-SAT v1 (graded 2026-12-15 from the run folder copied back from the Inspiron)

Made with AI agents working in the name of MV2 of Munim, Inc. No human expert has checked this.
Pre-registration: ADDENDUM_FAM5_SAT_V1.md (committed 2026-12-09 before any result).
Script: ascon_family5_sat.py 0.1.0, solver CaDiCaL 1.9.5 through python-sat 1.9.dev26, Python 3.14.4,
on the Inspiron (4 slow threads), 3 lanes, budget 540 minutes.

## Headline

**No verdict on the family question.** The whole-family 5-round instance (Q2, <= 66) did not finish
in the budget, so neither "67 is the family's five-round floor" nor a cheaper trail is established.
This is an inconclusive run, not a negative result about Ascon.

## What the run did

| Task | What it asks | Status | Seconds |
|---|---|---|---|
| C1 | 5 rounds <= 67 with the record v fixed; expect SAT 14-11-9-7-26 | SAT, counts 14-11-9-7-26, check_trail ok | 26.8 |
| C2 | 5 rounds <= 66, record v fixed; expect UNSAT | UNSAT | 30.1 |
| C3 | 4 rounds <= 41, record v fixed; expect SAT 14-11-9-7 | SAT, counts 14-11-9-7, check_trail ok | 7.9 |
| C4 | 4 rounds <= 40, record v fixed; expect UNSAT | UNSAT | 17.4 |
| C5 | 4 rounds <= 40, o4 weight <= 5 (v free); expect UNSAT | no answer in 540 min | - |
| C6, Q3-Q7 | never started (they queue behind C5 in lane 3) | not run | - |
| Q1 | 4 rounds <= 40, whole family | no answer in 540 min | - |
| Q2 | 5 rounds <= 66, whole family (THE QUESTION) | no answer in 540 min | - |

(The script's summary.json labels all of these "TIMEOUT"; C6 and Q3-Q7 have no CNF file because they
never began. The summary's `model_calibrated: false` is true only in the strict pre-registered sense
that C5 and C6 did not hold.)

## What this does and does not show

- C1-C4 held exactly as pre-registered: with the record's round-3 word fixed, the model reproduces
  the record (67, 14-11-9-7-26, and the 4-round 41) and finds nothing cheaper (66 and 40 UNSAT, solver
  results, no DRAT certificate kept). This is evidence the CNF encodes the record trail correctly.
- It is NOT evidence about the rest of the family: C5 has v free and was already too hard.
- Cause of the miss (read from the Inspiron journal): the job used `CPUWeight=1`. Three solver
  processes consumed 5 h 19 min of CPU in 9 h 0 min of wall time, about 20% of what three lanes could
  have used; each lane then spent its remaining time inside one hard instance with no per-task timeout.
  So the run measured "about 1.8 CPU-hours per lane", not "the instance is out of reach".
- Peak memory 351 MB; memory was never the limit.

## Consequences (pre-registered in ADDENDUM_FAM5_SAT_V2.md)

1. Do not read C5/C6/Q1-Q7 as failed claims. They are unanswered.
2. Next attempt: ascon_family5_sat2.py 0.2.0 splits the family into bands by wt(v) (the number of
   active S-boxes in round 3), gives each band its own wall-clock timeout, and runs on a machine with
   normal CPU weight. Each finished band is a solver result by itself.
3. The two paired o1/v weight 1-4 diagnostics (commits of 2026-12-09 09:05): both `nocand` tests
   landed (acc4b13 o1, 712563c v), so by pre-registration no v0.3 candidate exists in those slices
   (the earlier fast failures were the search cap, not a cheap round 1). Per-weight tests landed for
   o1 k=2,3,4 and v k=1,2,4; the o1 k=1 and v k=3 tests did not land and stay open (they are not claims).
   The `hascand` twins did not land, consistent with `nocand`.
