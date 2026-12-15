# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc. (mv2@munimtech.com).
"""Structure tests for ascon_family5_sat2 (no SAT solver needed): the weight bands of v
partition 1..64 exactly, the task table is well formed, and a band instance is the family
instance plus cardinality clauses on the round-3 output row x4 only."""
import unittest

import ascon_family5_sat2 as B


class BandStructure(unittest.TestCase):
    def test_version(self):
        self.assertEqual(B.__version__, "0.2.0")

    def test_partition(self):
        self.assertTrue(B.band_partition_ok())
        self.assertFalse(B.band_partition_ok([(1, 4), (5, 5), (7, 64)]))
        self.assertFalse(B.band_partition_ok([(1, 5), (5, 64)]))

    def test_tasks(self):
        for name, spec in B.TASKS.items():
            self.assertLessEqual(1, spec["lo"], name)
            self.assertLessEqual(spec["lo"], spec["hi"], name)
            self.assertLessEqual(spec["hi"], 64, name)
            self.assertIn(spec["rounds"], (4, 5), name)
        self.assertEqual(B.BANDS["B5"]["bound"], 66)
        self.assertIn("B1-4", B.BANDS)
        self.assertIn("B33-64", B.BANDS)

    def test_deal(self):
        lanes = B.deal(["a", "b", "c", "d", "e"], 2)
        self.assertEqual(lanes, [["a", "c", "e"], ["b", "d"]])
        self.assertEqual(sorted(sum(B.deal(list("abcdefg"), 4), [])), list("abcdefg"))

    def test_band_adds_cardinality_only(self):
        _m, base, nv = B.S.family_cnf(4, 41)
        m, cl, nv2 = B.band_cnf(4, 41, 9, 9)
        self.assertEqual(cl[:len(base)], base)
        self.assertGreater(len(cl), len(base))
        self.assertGreater(nv2, nv)
        vvars = {m.y[2][4][j] for j in range(64)}
        extra_vars = {abs(l) for c in cl[len(base):] for l in c}
        # extra clauses mention only the 64 v variables and fresh counter variables
        self.assertTrue(all(x in vvars or x > nv for x in extra_vars))


if __name__ == "__main__":
    unittest.main()
