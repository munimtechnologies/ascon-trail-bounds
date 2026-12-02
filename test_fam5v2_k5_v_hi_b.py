# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim G1n-v-hi-b of RESULTS_FAM5_V2.md (stated before this test ran), the anchor-v
slice of claim G1n for weight 5 with the second-lowest set bit of v in 32..63, checked
exhaustively with ascon_family5.py v0.2: no member of the one-word record family in this
slice is a "candidate" (a round 1 reaching <= 40 over 4 rounds or <= 66 over 5).
Undecided members are allowed. Slice a covers the second-lowest bit in 1..31; together
they cover all weight-5 v. The count scanned is sum over p1 of C(63 - p1, 3)."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "v"
K = 5
P1_LO, P1_HI = 32, 63


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F5 = _load("ascon_family5")


class TestClaim(unittest.TestCase):
    def test_no_candidate(self):
        self.assertEqual(F5.__version__, "0.2.0")
        s = F5.run(ANCHOR, K, P1_LO, P1_HI)
        expected = sum(math.comb(63 - p, K - 2) for p in range(P1_LO, P1_HI + 1))
        self.assertEqual(s["enumerated"], expected)
        self.assertEqual(s["candidates"], 0)


if __name__ == "__main__":
    unittest.main()
