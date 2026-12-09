# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim H3-v-k2 of ADDENDUM_FAM5_SAT_V1.md (stated before this test ran), checked
exhaustively with ascon_family5_v3.py v0.3: every member of the one-word record family
whose anchor word v (the round-3 output row x4) has exactly 2 active columns is decided
"ok" (none undecided): at least 41 active S-boxes over 4 rounds and at least 67 over 5."""

import importlib.util
import math
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "v"
K = 2


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F3 = _load("ascon_family5_v3")


class TestClaim(unittest.TestCase):
    def test_all_ok(self):
        self.assertEqual(F3.__version__, "0.3.0")
        s = F3.run3(ANCHOR, K)
        self.assertEqual(s["enumerated"], math.comb(63, K - 1), (ANCHOR, K))
        bad = [r for r in s["rows"] if r["status"] != "ok"]
        self.assertEqual(bad, [], (ANCHOR, K))


if __name__ == "__main__":
    unittest.main()
