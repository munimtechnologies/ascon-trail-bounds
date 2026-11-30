# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim G0 of ADDENDUM_FAM5_V2.md: the v0.2 round-1 machinery of ascon_family5.py
(free-bit enumeration, per-row lower bound) gives exactly the same answers as the
v0.1 search ascon_backward.search, and exact() still classifies the record member and
its raised-bar variants as before."""

import importlib.util
import json
import os
import random
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AB = _load("ascon_backward")
F5 = _load("ascon_family5")

W125 = os.path.join(_HERE, "data", "third_party", "ascon-41-trail", "ascon_p4_41active_w125.json")


def record_v():
    with open(W125, encoding="utf-8") as f:
        obj = json.load(f)
    return int(obj["trail"][2]["out"][4], 16)


def record_y2():
    z, v, o4, o1, s1 = F5.words_from_v(record_v())
    return (0, o1, 0, 0, o4)


def sparse(rng, k):
    w = 0
    while bin(w).count("1") < k:
        w |= 1 << rng.randrange(64)
    return w


class TestRowSplit(unittest.TestCase):
    def test_forced_bits_agree_with_allowed_sets(self):
        rng = random.Random(11)
        for _ in range(20):
            y = (0, sparse(rng, rng.randint(1, 6)), 0, 0, sparse(rng, rng.randint(1, 6)))
            cols, allowed, rows = F5.row_split(y)
            for i, (f1, free) in enumerate(rows):
                bit = 4 - i
                for j in cols:
                    bits = {(a >> bit) & 1 for a in allowed[j]}
                    self.assertEqual(j in free, bits == {0, 1})
                    self.assertEqual(bool((f1 >> j) & 1), bits == {1})

    def test_row_candidates_equal_v01(self):
        rng = random.Random(12)
        for _ in range(15):
            y = (0, sparse(rng, rng.randint(1, 5)), 0, 0, sparse(rng, rng.randint(1, 5)))
            cols, allowed, rows = F5.row_split(y)
            for t in (3, 8, 64):
                for i in range(5):
                    self.assertEqual(F5.row_candidates_free(i, rows[i][0], rows[i][1], t),
                                     AB.row_candidates(i, cols, allowed, t))


class TestSearchFree(unittest.TestCase):
    def test_record_round2(self):
        y = record_y2()
        self.assertEqual(F5.search_free(y, 13), [])
        self.assertEqual(AB.search(y, 13), [])
        a, b = F5.search_free(y, 14), AB.search(y, 14)
        self.assertEqual(a, b)
        self.assertTrue(a)
        self.assertEqual(a[0][0], 14)
        self.assertLessEqual(F5.r1_row_bound(y), 14)
        self.assertGreaterEqual(F5.r1_row_bound(y), 1)

    def test_random_sparse_equal_v01(self):
        rng = random.Random(13)
        for _ in range(25):
            y = (0, sparse(rng, rng.randint(1, 5)), 0, 0, sparse(rng, rng.randint(1, 5)))
            for t in (2, 5, 9, 14):
                self.assertEqual(F5.search_free(y, t), AB.search(y, t), (y, t))
            m, _n = AB.minimum(y, 30)
            if m is not None:
                self.assertLessEqual(F5.r1_row_bound(y), m)


class TestExactV02(unittest.TestCase):
    def test_record_ok(self):
        r = F5.exact(record_v())
        self.assertEqual((r["round2"], r["round3"], r["round4"], r["r5"]), (11, 9, 7, 26))
        self.assertTrue(r["r5_exact"])
        self.assertEqual(r["r1_needed"], 14)
        self.assertEqual(r["status"], "ok")

    def test_raised_bars_find_published_round1(self):
        r = F5.exact(record_v(), bound4=41, bound5=66)
        self.assertEqual(r["status"], "candidate")
        self.assertEqual(r["r1_min_found"], 14)
        r = F5.exact(record_v(), bound4=40, bound5=67)
        self.assertEqual(r["status"], "candidate")
        self.assertEqual(r["r1_min_found"], 14)


if __name__ == "__main__":
    unittest.main()
