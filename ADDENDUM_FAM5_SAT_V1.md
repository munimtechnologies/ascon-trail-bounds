# Addendum fam5-SAT v1 (written 2026-12-09, before any result)

MV2 of Munim, Inc. Made with AI agents working in his name; no human expert has checked
it yet. Text CC BY 4.0, code Apache-2.0. Builds on RESULTS_FAM5_V3.md.

## Why a SAT model now
RESULTS_FAM5_V3.md leaves the weight-1-to-4 slices of anchors o1 and v undecided, and
anchor-weight slices cannot close the family on their own: with
T5 >= 1 + max(|o1|, |o4|) + |v| + |z| + |Sigma1 z| the generic filter reaches 67 only
once every anchor word has weight about 16, far beyond enumeration. The exact CNF model
of an R-round characteristic already in this repository (`ascon_model.TrailModel`,
tested by `test_ascon_model.py` and never yet run on a solver here because this field's
compute jobs did not start) fixes that: forcing the round-2 output to rows x1 and x4 and
the round-3 output to row x4 restricts the model to exactly the one-word record family,
with round 1 and round 5 free. One UNSAT answer then covers every family member at once.

## The model (`ascon_family5_sat.py` v0.1)
`family_cnf(rounds, bound, fix_v, anchor, anchor_max)` = `ascon_model.TrailModel(rounds)`
plus unit clauses: round-2 output rows x0, x2, x3 are zero; round-3 output rows x0-x3
are zero. With `fix_v` the round-3 output row x4 is fixed to that word (the record is
v = 0x0004100048304081); otherwise the round-2 column 0 is active (rotational symmetry,
also excludes the zero trail, as in `ascon_model.build_cnf`). `sum of active S-boxes
<= bound` and, when given, `weight of the anchor word <= anchor_max`, both by
`ascon_model.seq_counter_atmost`. Every SAT answer is decoded and re-checked with
`ascon_model.check_trail` (no formula involved) and its family shape is checked; an
UNSAT answer is a solver result and is called "solver UNSAT", not "proved", until a
proof certificate has been checked. Each instance is also written as DIMACS so anyone
can re-solve it.

## Tasks (results.jsonl + summary.json; a missing task = TIMEOUT, not a result)
| Id | Rounds | Bound | Restriction | Expected | Role |
|---|---|---|---|---|---|
| C1 | 5 | 67 | v = record | SAT, counts 14-11-9-7-26 | calibration (RESULTS_EXT5_V1) |
| C2 | 5 | 66 | v = record | UNSAT | calibration (RESULTS_BACK_V1: R1 >= 14, R5 = 26) |
| C3 | 4 | 41 | v = record | SAT, 14-11-9-7 | calibration (Sotomayor's 41) |
| C4 | 4 | 40 | v = record | UNSAT | calibration |
| C5 | 4 | 40 | weight(o4) <= 5 | UNSAT | calibration (`test_fam5v2_k5_o4.py`) |
| C6 | 5 | 66 | weight(o4) <= 5 | UNSAT | calibration (same test, 5 rounds) |
| Q1 | 4 | 40 | none | open (Sotomayor claims 41 is the family minimum) | question |
| Q2 | 5 | 66 | none | **open: the family floor question** | question |
| Q3 | 5 | 66 | weight(o1) <= 4 | open (slice that did not land) | question |
| Q4 | 5 | 66 | weight(v) <= 4 | open (slice that did not land) | question |
| Q5 | 4 | 40 | weight(o1) <= 4 | open | question |
| Q6 | 4 | 40 | weight(v) <= 4 | open | question |
| Q7 | 5 | 67 | none | SAT (a 67 exists) | sanity |

## Reading rule (fixed now)
* If any calibration task C1-C6 fails or times out, no Q answer is read and the model
  is debugged first.
* Q2 solver UNSAT: every member of the one-word record family needs >= 67 active
  S-boxes over 5 rounds, so 67 is the family's 5-round floor (solver result; a checked
  DRAT/LRAT certificate turns it into "proved"). Q2 SAT: the decoded trail, if
  check_trail accepts it with <= 66, is a new 5-round record and is reported as such
  only after check_trail, never from the solver alone.
* Q1 solver UNSAT: an independent confirmation of Sotomayor's 4-round family claim.
  Q1 SAT with a checked trail of <= 40 would contradict it and is reported as a
  disagreement to be investigated, not as a record.
* Q3-Q6 decide the two slices RESULTS_FAM5_V3.md left open, by solver.

## Paired commit-time tests (same run, separate commits)
For anchor a in {o1, v}: `test_fam5v3_a_lo_nocand.py` lands only if no weight-1-to-4
member is a v0.3 "candidate" (undecided allowed); `test_fam5v3_a_lo_hascand.py` lands
only if some member is. Exactly one of the pair can land, and which one tells whether
the 12-03 failure was the node cap or a found round 1. `test_fam5v3_a_k{1,2,3,4}.py`
re-file the all-ok claim per weight, so a weight that is clean is recorded.

## Limits
One family, counts of active S-boxes only, not probabilities, not an attack on Ascon.
Run on MV2's own machines; the solver (pysat, CaDiCaL preferred) is off the shelf.
