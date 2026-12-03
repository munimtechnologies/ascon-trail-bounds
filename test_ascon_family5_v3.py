# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc.
"""Claim H0 of ADDENDUM_FAM5_V3.md (stated before this test ran): the support-driven
round-1 search r1_cover_search of ascon_family5_v3.py is exact. On round-2 outputs
built from a sparse round-1 output (so that the true minimum is small) it must agree
with the v0.1 exhaustive search ascon_backward: no solution one below the true minimum,
a solution at the minimum. exact3 must leave the record member's v0.2 verdict unchanged
and, when forced onto the cover path, still call it ok."""

import importlib.util
import os
import random
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AM = _load("ascon_model")
AB = _load("ascon_backward")
F5 = _load("ascon_family5")
F3 = _load("ascon_family5_v3")

# Round-3 output row x4 and round-2 output of Sotomayor's weight-125, 41-active trail
# (data/third_party/ascon-41-trail/ascon_p4_41active_w125.json, rounds 3 and 2).
RECORD_V = 0x0004100048304081
RECORD_Y2 = (0, 0x0000D08001224020, 0, 0, 0x0000000008200080)


def y2_from_sparse_y1(rng, rows, r):
    """A round-2 S-box output whose round-2 input is L(y1) for a y1 supported on r
    columns in the given rows, with a random allowed output in every active column."""
    table = AM.ddt()
    cols = rng.sample(range(64), r)
    y1 = [0, 0, 0, 0, 0]
    for i in rows:
        for s in cols:
            if rng.random() < 0.8:
                y1[i] |= 1 << s
    if not any(y1):
        y1[rows[0]] |= 1 << cols[0]
    x2 = AM.linear(tuple(y1))
    out = [0, 0, 0, 0, 0]
    for j in range(64):
        a = AM.column(x2, j)
        if a:
            b = rng.choice([b for b in range(1, 32) if table[a][b] > 0])
            for i in range(5):
                if (b >> (4 - i)) & 1:
                    out[i] |= 1 << j
    return tuple(out)


class TestTables(unittest.TestCase):
    def test_version(self):
        self.assertEqual(F3.__version__, "0.3.0")
        self.assertEqual(F5.__version__, "0.2.0")

    def test_toggle_tables(self):
        tog, src, reach = F3.cover_tables()
        rng = random.Random(31)
        for _ in range(50):
            u = rng.getrandbits(64)
            for i in range(5):
                acc = 0
                for s in range(64):
                    if (u >> s) & 1:
                        acc ^= tog[i][s]
                self.assertEqual(acc, AM.linear(tuple(u if r == i else 0 for r in range(5)))[i])
        for i in range(5):
            for j in range(64):
                self.assertEqual(len(src[i][j]), 3)
                for s in src[i][j]:
                    self.assertTrue((tog[i][s] >> j) & 1)
        self.assertEqual(max(bin(w).count("1") for w in reach), 11)

    def test_o4_only_column_has_every_bit_free(self):
        allowed = AB.allowed_inputs((0, 0, 0, 0, 1))[0]
        self.assertEqual(set(allowed), {0b00011, 0b00110, 0b01001, 0b01010, 0b01100,
                                        0b01101, 0b01110, 0b10010, 0b11010, 0b11100})


class TestCoverSearchExact(unittest.TestCase):
    def _check(self, y, m):
        if m > 1:
            sol, _n = F3.r1_cover_search(y, m - 1, cap=400000)
            self.assertIsNone(sol, (y, m))
        sol, _n = F3.r1_cover_search(y, m, cap=400000)
        self.assertIsNotNone(sol, (y, m))
        self.assertEqual(AB.prepend_count(sol), m)

    def test_one_row_sparse_y1_agree_with_v01(self):
        rng = random.Random(32)
        checked = 0
        for _ in range(24):
            r = rng.randint(1, 4)
            y = y2_from_sparse_y1(rng, [rng.randrange(5)], r)
            if len(AB.active_columns(y)) > 12:
                continue
            m, _n = AB.minimum(y, r)
            self.assertIsNotNone(m)
            self._check(y, m)
            checked += 1
        self.assertGreaterEqual(checked, 12)

    def test_two_row_sparse_y1_agree_with_v01(self):
        rng = random.Random(33)
        checked = 0
        for _ in range(12):
            r = rng.randint(1, 2)
            y = y2_from_sparse_y1(rng, rng.sample(range(5), 2), r)
            if len(AB.active_columns(y)) > 12:
                continue
            m, _n = AB.minimum(y, r)
            self.assertIsNotNone(m)
            self._check(y, m)
            checked += 1
        self.assertGreaterEqual(checked, 6)

    def test_static_bounds_on_record_round2(self):
        z, v, o4, o1, _s1 = F5.words_from_v(RECORD_V)
        self.assertEqual((0, o1, 0, 0, o4), RECORD_Y2)
        for t in (1, 2):
            sol, _n = F3.r1_cover_search(RECORD_Y2, t, cap=400000)
            self.assertIsNone(sol)


class TestExact3(unittest.TestCase):
    def test_record_unchanged(self):
        r = F3.exact3(RECORD_V)
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["decided_by"], "v0.2")
        self.assertEqual(r["r1_needed"], 14)

    def test_cover_path_on_record_with_low_bars(self):
        # max_free=0 sends the record member to the cover path. With bars lowered to
        # 29 (4 rounds) and 55 (5 rounds) it needs a round 1 of at most 2, which does not
        # exist (the true minimum is 14), so the verdict must be ok, decided by cover.
        r = F3.exact3(RECORD_V, bound4=29, bound5=55, max_free=0, cover_cap=400000)
        self.assertEqual(r["r1_needed"], 3)
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["decided_by"], "cover")


if __name__ == "__main__":
    unittest.main()
