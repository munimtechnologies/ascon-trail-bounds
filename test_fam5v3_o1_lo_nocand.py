# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Paired diagnostic claim of ADDENDUM_FAM5_SAT_V1.md (stated before this test ran),
checked exhaustively with ascon_family5_v3.py v0.3: no member of the one-word record
family whose anchor word o1 has 1 to 4 active columns is a v0.3 "candidate" (a round-2
input with a round 1 cheap enough for <= 40 over 4 rounds or <= 66 over 5, R5 as
bounded). "undecided" (node cap) members are allowed here. This file lands only if that
holds; its twin test_fam5v3_o1_lo_hascand.py lands only if it does not."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "o1"
KS = (1, 2, 3, 4)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F3 = _load("ascon_family5_v3")


class TestClaim(unittest.TestCase):
    def test_no_candidate(self):
        self.assertEqual(F3.__version__, "0.3.0")
        for k in KS:
            s = F3.run3(ANCHOR, k)
            self.assertEqual(s["enumerated"], math.comb(63, k - 1), (ANCHOR, k))
            cands = [r for r in s["rows"] if r["status"] == "candidate"]
            self.assertEqual(cands, [], (ANCHOR, k))


if __name__ == "__main__":
    unittest.main()
