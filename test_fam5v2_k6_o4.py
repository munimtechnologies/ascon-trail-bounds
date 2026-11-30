# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim G2 of ADDENDUM_FAM5_V2.md (stated before this test ran), anchor o4, checked
exhaustively with ascon_family5.py v0.2: every record-family member whose anchor word
has exactly 6 active columns (C(63, 5) = 7,028,847 words up to rotation) is decided
"ok": at least 41 active S-boxes over 4 rounds and at least 67 over 5."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "o4"
K = 6
P1_LO, P1_HI = 1, 63


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F5 = _load("ascon_family5")


class TestClaim(unittest.TestCase):
    def test_all_ok(self):
        self.assertEqual(F5.__version__, "0.2.0")
        s = F5.run(ANCHOR, K, P1_LO, P1_HI)
        expected = sum(math.comb(63 - p, K - 2) for p in range(P1_LO, P1_HI + 1))
        self.assertEqual(s["enumerated"], expected)
        bad = [r for r in s["rows"] if r["status"] != "ok"]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
