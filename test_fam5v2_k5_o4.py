# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim G1-o4 of RESULTS_FAM5_V2.md (stated before this test ran), the anchor-o4 slice
of claim G1, checked exhaustively with ascon_family5.py v0.2: every member of the
one-word record family whose anchor word o4 has 1 to 5 active columns is decided "ok",
i.e. needs at least 41 active S-boxes over 4 rounds and at least 67 over 5. The record
member has o4 of weight 3, so it falls in this slice (its exact 11-9-7 / 67 counts are
checked separately in test_ascon_family5_free.py). The weight-k anchor words, with the
lowest set bit put at bit 0, number C(63, k - 1)."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "o4"
KS = (1, 2, 3, 4, 5)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F5 = _load("ascon_family5")


class TestClaim(unittest.TestCase):
    def test_all_ok(self):
        self.assertEqual(F5.__version__, "0.2.0")
        for k in KS:
            s = F5.run(ANCHOR, k)
            self.assertEqual(s["enumerated"], math.comb(63, k - 1), (ANCHOR, k))
            bad = [r for r in s["rows"] if r["status"] != "ok"]
            self.assertEqual(bad, [], (ANCHOR, k))


if __name__ == "__main__":
    unittest.main()
