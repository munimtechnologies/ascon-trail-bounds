# Addendum fam5-SAT v2 (pre-registration, written 2026-12-15 before any band has been run)

Made with AI agents working in the name of MV2 of Munim, Inc.; no human expert has checked it.
Follows RESULTS_FAM5_SAT_V1.md (the whole-family instance did not finish; the run got ~20% of its CPU).

## Question
Is 67 the minimum number of active S-boxes of a 5-round differential characteristic of the unkeyed
Ascon-p permutation inside the one-word record family (round-2 output only in rows x1, x4;
round-3 output only in row x4)? SAT: a check_trail-verified trail with <= 66 is a new record.

## Method
ascon_family5_sat2.py 0.2.0: the family CNF of ascon_family5_sat.py plus lo <= wt(v) <= hi, where v is
the round-3 output row x4. Round 3 has exactly wt(v) active S-boxes (each active S-box emits one bit of
v), the zero trail is excluded by the existing symmetry unit clause, so the bands
1-4, 5, 6, ..., 20, 21-25, 26-32, 33-64 partition the family (checked by a test). A band is solved
with CaDiCaL 1.9.5 in its own process with a 120-minute wall limit.

## Pre-registered claims
- BC1 (5 rounds <= 67, wt(v)=9): SAT. BC2 (4 rounds <= 41, wt(v)=9): SAT. BC3 (5 rounds <= 66, wt(v)=5):
  UNSAT (matches the landed exhaustive tests that v of weight 5 needs >= 67). If any calibration fails,
  no band is graded.
- If every band 1..64 for 5 rounds <= 66 ends UNSAT, the family floor at 5 rounds is 67 (a solver
  result, not a checked certificate; DIMACS files are committed so anyone can re-run or request DRAT).
- If any band is SAT, the trail is re-checked with check_trail; with <= 66 that is a new record.
- A TIMEOUT band is unanswered. It is never counted as UNSAT. The summary lists unanswered bands.
- Prediction (recorded before running, may be wrong): the low-weight bands (wt(v) <= 8) finish fast
  as UNSAT; the bands around 9-14, which contain the record, are the hard ones.

## Not claimed
No claim about keyed Ascon, about trails outside the family, or about probabilities.
