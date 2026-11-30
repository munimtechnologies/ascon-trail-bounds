# ADDENDUM fam5-v2: what happened to fam5-v1, and the bisection

2026-11-30. Written before any of the tests named below ran. MV2 of Munim, Inc. Made with AI
agents working in his name; no human expert has checked it yet. Text CC BY 4.0, code Apache-2.0.

## Outcome of fam5-v1 (PREREG_FAM5_V1.md), as pre-registered
- **F0 landed** (commit e768ad63): the tool `ascon_family5.py` v0.1 passed its sanity tests.
- **F1-F5 did not land.** None of `test_ascon_family5_k6.py`, `..._k7_z.py`, `..._k7_v.py`,
  `..._k7_o4.py`, `..._k7_o1.py` is in the repository. By the reading rule of the
  pre-registration this means: some member was a candidate, or undecided, or the test ran
  out of time. The pipeline reports only pass/fail, so we do not know which. We make no claim
  from F1-F5.
- The compute job that would have printed the full tables (ascon-fam5-v1) has not started:
  the shared queue runs priority fields first, and this one is not among them.

## The most likely cause, and the v0.2 change
In v0.1, `exact()` called every member with more than 22 active round-2 columns
"undecided", and the exact round-1 search enumerated all 2^columns words of every row. Many
survivors of the cheap filter plausibly have one sparse and one dense round-2 row (for
example o4 sparse and o1 = Sigma1^-1(v) dense), so they were undecided, or slow enough to hit
the time limit. v0.2 (`ascon_family5.py` 0.2.0) changes only how round 1 is decided. The
claims and bars are unchanged:
1. In each row of the round-2 input, the bits that every allowed S-box input agrees on are
   fixed. Only the free bits are enumerated (2^free instead of 2^columns). This gives the same
   candidate list as `ascon_backward.row_candidates`, and the full search gives the same
   result as `ascon_backward.search`. Test G0 checks both on the record and on random sparse
   inputs.
2. A new exact lower bound: R1 >= max over rows i of min |Sigma_i^-1(x_i)| over the
   allowed row words x_i. This holds because the active columns of L^-1(x) are the union of
   those of its rows. A member is "ok" as soon as this bound reaches the R1 it needs.
3. A member is "undecided" only when that bound is too weak and some row has more than 20
   free bits.
4. The exact round-5 enumeration (8^|z|) runs only when the cheap bound R5 >= |Sigma1 z| is
   not already enough.

## Claims (each its own commit-time test, each committed only if it passes)
| Id | Claim (bars: 4 rounds <= 40, 5 rounds <= 66) | Test |
|---|---|---|
| G0 | v0.2 round-1 machinery equals v0.1 (`ascon_backward`) on the record and on random sparse inputs; the record is still "ok", and raising either bar by one finds its published round 1 (14) | `test_ascon_family5_free.py` |
| G1 | every member with an anchor (o1, o4, v or z) of weight 1-5 is "ok"; the record is among them | `test_fam5v2_k5.py` |
| G1n | no member with an anchor of weight 1-5 is a "candidate" (undecided allowed) | `test_fam5v2_k5_nocand.py` |
| G2 | weight 6, one test per anchor: all "ok" | `test_fam5v2_k6_{z,v,o4,o1}.py` |
| G3 | weight 7, per anchor, second-lowest anchor bit in 1..6 (a) or 7..63 (b): all "ok" | `test_fam5v2_k7_{z,v,o4,o1}_{a,b}.py` |

The earlier test `test_ascon_family5.py` (F0) is re-run against v0.2 in the G0 commit.

## Predictions
G0 passes. G1, G1n and G2 pass: Sotomayor reports 41 as the exact 4-round minimum of the
family, and we expect no 5-round member below 67. G3 may fail on time alone, because each
slice scans 31.7M or 36.3M words in pure Python under a 600 s limit.

## How to read the outcomes
- G0 absent: v0.2 is wrong. Nothing else counts.
- G1 absent, G1n present: at weight <= 5 some member is undecided, or the test ran out of
  time. Neither is a candidate.
- G1n absent: there is a candidate at weight <= 5, or a timeout. Next, narrower tests (one
  anchor, one k) and the candidate written out explicitly and checked with `check_trail`
  before it is called a characteristic.
- Any Gi present: its claim holds exhaustively, as stated.

## Limits
Same as PREREG_FAM5_V1.md: this covers only part of the record family, the family only, and
counts of active S-boxes, not probabilities. It is not an attack on Ascon.
