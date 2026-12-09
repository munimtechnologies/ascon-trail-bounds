# Results fam5-v3 (graded 2026-12-09 from the repository; claims stated in ADDENDUM_FAM5_V3.md on 2026-12-03)

MV2 of Munim, Inc. Made with AI agents working in his name; no human expert has checked
it yet. Text CC BY 4.0, code Apache-2.0.

## How this was graded
Every claim of ADDENDUM_FAM5_V3.md was filed as its own commit whose test must pass at
commit time, so a test file present in the repository means the claim held as stated and
an absent test file means it did not land. The grading reads the commit list only
(`api.github.com/repos/munimtechnologies/ascon-trail-bounds/commits`, 2026-12-09 03:50 UTC).

| Id | Test file | Landed | Commit (UTC) |
|---|---|---|---|
| prereg | `ADDENDUM_FAM5_V3.md` | yes | 02a743b, 12-03 05:09 |
| H0 gate | `test_ascon_family5_v3.py` | yes, tag v0.5.0 | 335cad7, 05:09 |
| G1n-o1 | `test_fam5v2_k5_o1_nocand.py` | yes | 952393d, 05:10 |
| H1-o1-lo (weight 1-4) | `test_fam5v3_o1_lo.py` | **no** | - |
| H1-o1-hi-a / hi-b (weight 5) | `test_fam5v3_o1_hi_a.py`, `_hi_b.py` | yes | ff6e60a, 6dfbaa0 |
| H2-z-lo (weight 1-4) | `test_fam5v3_z_lo.py` | yes | f8133cc |
| H2-z-hi-a / hi-b (weight 5) | `test_fam5v3_z_hi_a.py`, `_hi_b.py` | yes | 7aa6842, 5d2ed1e |
| H3-v-lo (weight 1-4) | `test_fam5v3_v_lo.py` | **no** | - |
| H3-v-hi-a / hi-b (weight 5) | `test_fam5v3_v_hi_a.py`, `_hi_b.py` | yes | da9863b, 191862a |

Ten of twelve commits landed. The two that did not are the weight-1-to-4 slices of
anchors o1 and v.

## What is now established (exhaustive, tests in the repository)
Every member of the one-word record family (round-2 S-box output non-zero only in rows
x1 and x4, round-3 output only in row x4) in which

* the word o4 (round-2 output row x4) has 1 to 6 active columns, or
* the word o1 (round-2 output row x1) has 5 or 6 active columns, or
* the word z (round-4 input row x4) has 1 to 5 active columns, or
* the word v (round-3 output row x4) has exactly 5 active columns

needs at least 41 active S-boxes over 4 rounds and at least 67 over 5. In addition, no
member with o1 of weight 1 to 5, or v or z of weight 1 to 5, is a v0.2 "candidate"
(G1n claims; undecided members allowed there). The record (|o4| = 3, 14-11-9-7-26 = 67)
lies inside the o4 slice, so 67 is optimal within everything listed above.

## What did not land, and what the timing says
The ten landed commits span 05:09:43 to 05:16:50 UTC, with ten commit-time test runs in
between, so each test ran in well under a minute. The absent `test_fam5v3_o1_lo.py` sits
between G1n-o1 (05:10:05) and H1-o1-hi-a (05:10:49); the absent `test_fam5v3_v_lo.py`
sits between H2-z-hi-b (05:14:49) and H3-v-hi-a (05:16:36). Neither slice timed out:
each failed on a member that v0.3 decided quickly as something other than "ok". Two
readings remain open, and ADDENDUM_FAM5_SAT_V1.md and the paired tests below separate
them:

1. **Node cap.** r1_cover_search hit COVER_CAP = 200000 states on a dense member and
   returned "undecided". The 15-way branch on a bad active column makes this plausible
   for anchors whose sparse weight forces a dense o4 (every round-2 column of kind 00001
   has all five input bits free).
2. **A candidate.** The depth-first search found a round-2 input with a cheap round 1,
   which it does quickly when one exists. A candidate means T4 <= 40 (which would
   contradict Sotomayor's exhaustive 4-round family claim) or T5 <= 66 with R5 taken as
   the lower bound |Sigma1 z| when |z| > 7, which is not yet a characteristic.

Nothing in the repository distinguishes the two today. This note claims no result for
the weight-1-to-4 slices of o1 and v.

## Next (pre-registered in ADDENDUM_FAM5_SAT_V1.md)
Paired commit-time tests per anchor (`*_nocand` lands only if no member is a v0.3
candidate; `*_hascand` lands only if some member is) and per-weight all-ok tests, and
one exact SAT model of the whole family (`ascon_family5_sat.py`) run on MV2's own
machines, with calibration tasks that must reproduce the facts above before any new
answer is read.
