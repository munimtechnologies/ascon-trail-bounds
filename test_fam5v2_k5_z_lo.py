# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim G1n-z-lo of RESULTS_FAM5_V2.md (stated before this test ran), the anchor-z
slice of claim G1n for weight 1 to 4, checked exhaustively with ascon_family5.py v0.2:
no member of the one-word record family whose anchor word z has 1 to 4 active columns is
a "candidate" (a member for which a round 1 reaching <= 40 active S-boxes over 4 rounds,
or <= 66 over 5, was found). Undecided members are allowed. A pass means no new
sub-41 (4-round) or sub-67 (5-round) characteristic hides in this slice. The weight-k
anchor words, lowest set bit at bit 0, number C(63, k - 1)."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "z"
KS = (1, 2, 3, 4)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F5 = _load("ascon_family5")


class TestClaim(unittest.TestCase):
    def test_no_candidate(self):
        self.assertEqual(F5.__version__, "0.2.0")
        for k in KS:
            s = F5.run(ANCHOR, k)
            self.assertEqual(s["enumerated"], math.comb(63, k - 1), (ANCHOR, k))
            self.assertEqual(s["candidates"], 0, (ANCHOR, k))


if __name__ == "__main__":
    unittest.main()
