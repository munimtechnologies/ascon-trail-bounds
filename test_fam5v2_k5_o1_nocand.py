# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim G1n-o1 of ADDENDUM_FAM5_V3.md (stated before this test ran), checked
exhaustively with ascon_family5.py v0.2 (no new code): no member of the one-word record
family whose anchor word o1 has 1 to 5 active columns is a "candidate" (a round 1
reaching <= 40 over 4 rounds or <= 66 over 5). Undecided members are allowed. This is
the weaker half of G1-o1 (all "ok"), which did not land on 2026-12-02; it tells a plain
"undecided" apart from a real candidate."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "o1"
KS = (1, 2, 3, 4, 5)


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
