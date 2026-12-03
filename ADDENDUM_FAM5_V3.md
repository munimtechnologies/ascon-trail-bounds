# Addendum fam5-v3 (written 2026-12-03, before any v0.3 result)

MV2 of Munim, Inc. Made with AI agents working in his name; no human expert has checked
it yet. Text CC BY 4.0, code Apache-2.0. Builds on PREREG_FAM5_V1.md, ADDENDUM_FAM5_V2.md
and RESULTS_FAM5_V2.md.

## Where fam5-v2 stands (read from the repository on 2026-12-03)
Each claim is committed only if its commit-time test passes, so a test file in the
repository means its claim holds as stated.

| Slice of the one-word record family | Landed claim |
|---|---|
| anchor o4, weight 1-5 (`test_fam5v2_k5_o4.py`, tag v0.4.0) | all "ok": >= 41 (4 rounds), >= 67 (5 rounds) |
| anchor o4, weight 6 and anchor o1, weight 6 | all "ok" |
| anchor z, weight 1-5 (three slices) | no "candidate" (undecided allowed) |
| anchor v, weight 1-5 (three slices) | no "candidate" (undecided allowed) |
| anchor o1, weight 1-5 (`test_fam5v2_k5_o1.py`) | **did not land** |

## Why anchor o1 at weight <= 5 did not land (our reading, not yet a measurement)
It cannot be time: the same slice size for anchor o4 landed, and anchor o1 at weight 6
(seven million words) landed. The likely cause is "undecided" members. For a round-2
S-box output column 00001 (active in row x4 only) the S-box allows the ten inputs
00011, 00110, 01001, 01010, 01100, 01101, 01110, 10010, 11010, 11100, so every input
bit is free in that column. When o1 is sparse, o4 = Sigma4^-1(Sigma1(o1)) is usually
dense, most round-2 columns are of this kind, every row has more than MAX_FREE = 20 free
bits, the v0.2 row bound drops to 1 and the member is "undecided". The same explains
why anchors z and v landed only as "no candidate". Claim G1n-o1 below tests the
"undecided, not candidate" reading directly.

## New method: ascon_family5_v3.py v0.3 (r1_cover_search)
Exact search for a round 1 with at most t active S-boxes in front of a fixed round-2
output, driven by the support of the round-1 output instead of the 2^free row words.
It builds the round-1 output bit by bit; each step either repairs a row that is non-zero
in an inactive round-2 column (three choices) or an active column whose pattern is not
an allowed S-box input (at most fifteen choices). Every branch stays inside any solution
it heads for, so the search is complete. Pruning is exact: at most t columns, each
new column reaches at most 11 round-2 columns, and a row can gain at most t minus its
current bits, each clearing at most 3 of its bits in inactive columns. A node cap gives "undecided", never "ok".
Every solution found is re-checked with ascon_backward.prepend_count and the DDT.
exact3 is v0.2's exact with only the "undecided" case sent to this search.

## Claims (each its own commit-time test; a missing test file = no claim)
| Id | Test | Claim |
|---|---|---|
| H0 | `test_ascon_family5_v3.py` | r1_cover_search agrees with the v0.1 exhaustive search on 36 round-2 outputs built from sparse round-1 outputs (none one below the minimum, one at it); exact3 keeps the record member's verdict, and forced onto the cover path still calls it ok |
| G1n-o1 | `test_fam5v2_k5_o1_nocand.py` | (v0.2 only) no member with anchor o1 of weight 1-5 is a candidate |
| H1-o1-lo / hi-a / hi-b | `test_fam5v3_o1_*.py` | every member with anchor o1 of weight 1-4 / weight 5 (second-lowest bit 1-31 / 32-63) is "ok", none undecided |
| H2-z-lo / hi-a / hi-b | `test_fam5v3_z_*.py` | the same for anchor z |
| H3-v-lo / hi-a / hi-b | `test_fam5v3_v_*.py` | the same for anchor v |

If H1-H3 all land, then together with the landed o4 slice: **every member of the
one-word record family in which any of the four words z, v, o4, o1 has at most five
active columns needs at least 41 active S-boxes over 4 rounds and at least 67 over 5.**
A slice that does not land is reported as not landed, never as a result.

## Reading rule
"ok" means proven for that member. "candidate" means a round 1 was found that brings the
lower bound to <= 40 (4 rounds) or <= 66 (5 rounds); it is a lead to be built into a full
characteristic and checked with check_trail, not a record. "undecided" and a timeout are
not results.

## Limits
This covers part of one family (the one holding every known record), counts of active
S-boxes only, not probabilities, and is not an attack on Ascon. No human expert has
checked it.
