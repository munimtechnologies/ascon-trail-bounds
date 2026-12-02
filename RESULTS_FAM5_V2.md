# RESULTS fam5-v2: what the bisection decided, and the per-anchor k<=5 split

2026-12-02. MV2 of Munim, Inc. Made with AI agents working in his name; no human expert
has checked it yet. Text CC BY 4.0, code Apache-2.0. The claims and bars are those stated
in ADDENDUM_FAM5_V2.md (written 2026-11-30, before any of these tests ran).

## What landed from the fam5-v2 bisection (2026-11-30)
Each claim is committed only if its commit-time test passes exhaustively, so a test file
in the repository means its claim holds as stated.

| Id | Status | What it establishes |
|---|---|---|
| G0 (`test_ascon_family5_free.py`) | landed, released v0.3.0 | v0.2 round-1 machinery equals the v0.1 search on the record and on random sparse inputs; the record is still "ok" and raising either bar by one recovers its published round 1 (14). |
| G2 anchor o4 (`test_fam5v2_k6_o4.py`) | landed | every family member whose anchor word o4 has weight exactly 6 needs >= 41 (4 rounds) and >= 67 (5 rounds). |
| G2 anchor o1 (`test_fam5v2_k6_o1.py`) | landed | the same for anchor o1 at weight 6 (7,028,847 words up to rotation). |
| G1, G1n | did not land | all four anchors, k = 1..5, in one test. |
| G2 anchor z, anchor v | did not land | one anchor each, weight 6. |
| G3 (all slices) | did not land | weight 7. |

## Why G1 and G1n did not land, and the fix
G1 and G1n each ran all four anchors across k = 1..5 inside a single test. G2 showed that
one anchor at weight 6 (o1: 7.0M words) finishes inside the 600 s commit limit, and that
anchors o4 and o1 are clean, while anchors z and v (weight 6) did not finish. So the most
likely reason G1 and G1n did not land is time: they repeat the F1-F5 mistake of lumping
many sub-runs. We make **no claim** from G1/G1n as they stood. The reading rule of
ADDENDUM_FAM5_V2.md keeps "candidate" (a possible new sub-67 characteristic) distinct from
"undecided" and from a timeout; nothing here asserts a candidate exists.

This run (2026-12-02) splits the k <= 5 question the way G2/G3 are split, one slice per
test, each sized to finish well inside 600 s:

| Test | Slice | Assertion |
|---|---|---|
| `test_fam5v2_k5_o1.py` | anchor o1, k = 1..5 | all "ok" |
| `test_fam5v2_k5_o4.py` | anchor o4, k = 1..5 | all "ok" |
| `test_fam5v2_k5_z_lo.py` | anchor z, k = 1..4 | no candidate |
| `test_fam5v2_k5_z_hi_a.py` | anchor z, k = 5, second-lowest bit 1..31 | no candidate |
| `test_fam5v2_k5_z_hi_b.py` | anchor z, k = 5, second-lowest bit 32..63 | no candidate |
| `test_fam5v2_k5_v_lo.py` | anchor v, k = 1..4 | no candidate |
| `test_fam5v2_k5_v_hi_a.py` | anchor v, k = 5, second-lowest bit 1..31 | no candidate |
| `test_fam5v2_k5_v_hi_b.py` | anchor v, k = 5, second-lowest bit 32..63 | no candidate |

For o1 and o4 (shown clean at weight 6) the slices assert the full "ok" bound. For z and v
(which did not finish at weight 6) the slices assert only the weaker, decisive half: no
member is a candidate, so no new sub-41 (4-round) or sub-67 (5-round) characteristic hides
there, while allowing "undecided" members whose dense round-2 row exceeds the exact-search
limit MAX_FREE = 20. The number of weight-k anchor words, with the lowest set bit fixed at
bit 0, is C(63, k - 1); each test checks ascon_family5.scan's own count against that, so a
pass is exhaustive over its slice.

## The diagnostic that separates timeout from candidate
A compute job (`fam5v2-diag-v1`, kind poc, no network) runs ascon_family5.py v0.2 over
anchors z and v for k = 1..6 and prints, per (anchor, k), the number of survivors,
candidates, undecided members and seconds, writing the full per-member rows (any candidate
with its round-2 input written out). That is the only way to learn, with certainty, whether
the weight-6 z/v tests failed on time, on undecided members, or on a real candidate. Security
compute is not a priority lane and has waited many days, so this answer may arrive in a later
run. Until then, the split tests above land whatever is fast and clean.

## Established region so far (exhaustive, tests in the repo)
- Anchor weight exactly 6, anchors o4 and o1: >= 41 (4r), >= 67 (5r).
- Plus every k <= 5 slice whose test is present in the repository.

## Limits
Same as PREREG_FAM5_V1.md and ADDENDUM_FAM5_V2.md: this covers part of the one-word record
family, the family only, and counts of active S-boxes, not differential probabilities. It is
not an attack on Ascon. No human expert has checked it.
