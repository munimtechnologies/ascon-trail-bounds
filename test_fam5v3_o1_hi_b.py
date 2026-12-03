# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim H1-o1-hi-b of ADDENDUM_FAM5_V3.md (stated before this test ran), checked
exhaustively with ascon_family5_v3.py v0.3: every member of the one-word record family
whose anchor word o1 has weight 5 with its second-lowest set bit in 32..63 is decided
"ok" (none undecided): at least 41 active S-boxes over 4 rounds and 67 over 5. Slice a
covers 1..31. The count scanned is the sum over p1 of C(63 - p1, 3)."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "o1"
K = 5
P1_LO, P1_HI = 32, 63


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F3 = _load("ascon_family5_v3")


class TestClaim(unittest.TestCase):
    def test_all_ok(self):
        self.assertEqual(F3.__version__, "0.3.0")
        s = F3.run3(ANCHOR, K, P1_LO, P1_HI)
        expected = sum(math.comb(63 - p, K - 2) for p in range(P1_LO, P1_HI + 1))
        self.assertEqual(s["enumerated"], expected)
        bad = [r for r in s["rows"] if r["status"] != "ok"]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
