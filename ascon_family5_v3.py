# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc. (mv2@munimtech.com).
"""ascon_family5_v3: ascon_family5.py v0.2 plus an exact support-driven round-1 search
that decides the members v0.2 leaves "undecided".

Why v0.2 leaves members undecided. For a round-2 S-box output column 00001 (active in
row x4 only, the common case when the word o4 is dense) the S-box allows the inputs
{00011, 00110, 01001, 01010, 01100, 01101, 01110, 10010, 11010, 11100}, so every one of
the five input bits is free in that column. A member with many such columns has more
than MAX_FREE = 20 free bits in every row, the 2^free row enumeration is skipped, the
row lower bound falls to 1, and the member is "undecided".

The new search (r1_cover_search). Round 1 has t or fewer active S-boxes exactly when
its output y1 has support S (a set of columns) with |S| <= t. The round-2 input is
x2 = L(y1), row by row x2_i = Sigma_i(u_i) with u_i = row i of y1, a subset of S. The
round-2 input must be zero in every column where the round-2 output is zero, and in
every active column j its 5-bit pattern must be an allowed S-box input for that
column's output. We build u bit by bit (each step sets one more bit (i, s) of y1):

  * if some row i of x2 has a 1 in an inactive column j, the final u_i must differ from
    the current one at an odd number of the positions s with bit j of Sigma_i(1 << s)
    set (three positions), so we branch over those not yet set;
  * otherwise, if some active column j has a pattern that is not allowed, the final
    state differs from the current one in some row i at column j, so we branch over the
    (at most 15) unset bits (i, s) that touch column j;
  * otherwise the current state is a solution.

Every branch keeps the current u inside any solution it is heading for, so the search
is complete; a state already seen is not searched again. Pruning, all exact:
|S| <= t; every active column outside the reach of S (columns touched by some
Sigma_i(1 << s), s in S) needs a new element of S, each of which reaches at most 11
columns; and row i can still gain at most t - |u_i| bits, each clearing at most 3 of
its 1s in inactive columns. Two static bounds are applied first: |S| >= ceil(c / 11) for c active columns,
and |S| >= ceil(W / 15), where W is the least total Hamming weight of allowed inputs over
the active columns (each bit of y1 changes 3 bits of x2, and y1 has at most 5|S| bits).
Any solution found is re-checked independently (ascon_backward.prepend_count and the
DDT). A node cap turns a search that is too large into "undecided", never into "ok".

exact3() is v0.2's exact() with one change: where v0.2 returns "undecided" (some row has
more than max_free free bits and the row bound is too weak), exact3 runs
r1_cover_search(y, r1_needed - 1) and returns "ok" (no round 1 that cheap exists),
"candidate" (one was found, round-2 input written out) or "undecided" (node cap hit).

Usage: python ascon_family5_v3.py --anchor o1 --k 1 2 3 --out OUT_DIR

Pure standard-library Python. Apache-2.0.
"""

import argparse
import importlib.util
import json
import os
import sys
import time

__version__ = "0.3.0"

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AM = _load("ascon_model")
AB = _load("ascon_backward")
AE = _load("ascon_extend")
F5 = _load("ascon_family5")

popcount = F5.popcount
MAX_FREE = F5.MAX_FREE
R5_EXACT_MAX = F5.R5_EXACT_MAX
COVER_CAP = 200000      # most distinct search states per member before "undecided"


class CoverCapExceeded(RuntimeError):
    pass


_TABLES = None


def cover_tables():
    """(tog, src, reach): tog[i][s] = Sigma_i(1 << s); src[i][j] = the positions s with
    bit j of tog[i][s] set; reach[s] = OR over rows of tog[i][s]."""
    global _TABLES
    if _TABLES is None:
        tog = [[F5.sigma(i, 1 << s) for s in range(64)] for i in range(5)]
        src = [[tuple(s for s in range(64) if (tog[i][s] >> j) & 1) for j in range(64)]
               for i in range(5)]
        reach = [tog[0][s] | tog[1][s] | tog[2][s] | tog[3][s] | tog[4][s] for s in range(64)]
        _TABLES = (tog, src, reach)
    return _TABLES


def _ceil_div(a, b):
    return -(-a // b)


def r1_cover_search(y, t, cap=COVER_CAP):
    """Look for an allowed round-2 input x2 (S-box output y) whose prepended round has at
    most t active S-boxes. Returns (x2 or None, number of states searched). None means
    no such x2 exists (exact). Raises CoverCapExceeded if more than cap states are
    needed."""
    tog, src, reach = cover_tables()
    cols = AB.active_columns(y)
    if not cols:
        raise ValueError("no active column")
    if t < 1:
        return None, 0
    allowed = AB.allowed_inputs(y)
    cmask = 0
    for j in cols:
        cmask |= 1 << j
    nonc = AM.MASK64 ^ cmask
    maxreach = max(popcount(w) for w in reach)
    maxtog = max(popcount(w) for row in tog for w in row)
    if _ceil_div(len(cols), maxreach) > t:
        return None, 0
    wmin = sum(min(popcount(a) for a in allowed[j]) for j in cols)
    if _ceil_div(wmin, 5 * maxtog) > t:
        return None, 0

    u = [0, 0, 0, 0, 0]
    x2 = [0, 0, 0, 0, 0]
    seen = set()

    def rec(S, cov, nS):
        key = u[0] | (u[1] << 64) | (u[2] << 128) | (u[3] << 192) | (u[4] << 256)
        if key in seen:
            return False
        seen.add(key)
        if len(seen) > cap:
            raise CoverCapExceeded("more than %d states" % cap)
        # Row budget: the final row i has at most t bits (it lies inside S), so at most
        # t - |u_i| bits can still be added to it, each clearing at most maxtog of its
        # 1s in inactive columns.
        for i in range(5):
            if maxtog * (t - popcount(u[i])) < popcount(x2[i] & nonc):
                return False
        opts = None
        for i in range(5):
            bad = x2[i] & nonc
            if bad:
                j = (bad & -bad).bit_length() - 1
                ui = u[i]
                opts = [(i, s) for s in src[i][j] if not (ui >> s) & 1]
                break
        if opts is None:
            a0, a1, a2, a3, a4 = x2
            for j in cols:
                pat = ((((a0 >> j) & 1) << 4) | (((a1 >> j) & 1) << 3) |
                       (((a2 >> j) & 1) << 2) | (((a3 >> j) & 1) << 1) | ((a4 >> j) & 1))
                if pat not in allowed[j]:
                    opts = [(i, s) for i in range(5) for s in src[i][j]
                            if not (u[i] >> s) & 1]
                    break
            if opts is None:
                return True
        for i, s in opts:
            bit = 1 << s
            if S & bit:
                S2, cov2, n2 = S, cov, nS
            else:
                n2 = nS + 1
                if n2 > t:
                    continue
                S2 = S | bit
                cov2 = cov | reach[s]
                if n2 + _ceil_div(popcount(cmask & ~cov2), maxreach) > t:
                    continue
            u[i] ^= bit
            x2[i] ^= tog[i][s]
            if rec(S2, cov2, n2):
                return True
            u[i] ^= bit
            x2[i] ^= tog[i][s]
        return False

    if rec(0, 0, 0):
        sol = tuple(x2)
        _verify_round2_input(y, sol, t)
        return sol, len(seen)
    return None, len(seen)


def _verify_round2_input(y, x2, t):
    """Independent check of a found round-2 input: allowed by the DDT in every column
    (zero where y is zero) and a prepended round of at most t active S-boxes."""
    table = AM.ddt()
    for j in range(64):
        a, b = AM.column(x2, j), AM.column(y, j)
        if (a == 0) != (b == 0) or (b and table[a][b] == 0):
            raise AssertionError("cover search returned an invalid x2 at column %d" % j)
    if AB.prepend_count(x2) > t:
        raise AssertionError("cover search returned x2 with too many active S-boxes")


def exact3(v, bound4=40, bound5=66, max_free=MAX_FREE, cover_cap=COVER_CAP):
    """v0.2's exact() with the undecided case sent to r1_cover_search."""
    out = F5.exact(v, bound4, bound5, max_free)
    out["decided_by"] = "v0.2"
    if out["status"] != "undecided" or cover_cap <= 0:
        return out
    z, v, o4, o1, _s1 = F5.words_from_v(v)
    y = (0, o1, 0, 0, o4)
    t = out["r1_needed"] - 1
    try:
        x2, nodes = r1_cover_search(y, t, cover_cap)
    except CoverCapExceeded:
        out["cover"] = "cap"
        return out
    out["cover_states"] = nodes
    out["decided_by"] = "cover"
    if x2 is None:
        out["status"] = "ok"
    else:
        out["status"] = "candidate"
        out["r1_found"] = AB.prepend_count(x2)
        out["round2_input"] = ["%016x" % w for w in x2]
    return out


def run3(anchor, k, p1_lo=1, p1_hi=63, bound4=40, bound5=66, cover_cap=COVER_CAP):
    """F5.scan + exact3 on one representative per rotation class."""
    t0 = time.time()
    hits, n = F5.scan(anchor, k, p1_lo, p1_hi, bound4, bound5)
    reps = sorted({F5.canonical(v) for v in hits})
    rows = [exact3(v, bound4, bound5, cover_cap=cover_cap) for v in reps]
    return {"anchor": anchor, "k": k, "p1_lo": p1_lo, "p1_hi": p1_hi,
            "bound4": bound4, "bound5": bound5, "enumerated": n,
            "survivors": len(hits), "classes": len(reps), "rows": rows,
            "candidates": sum(r["status"] == "candidate" for r in rows),
            "undecided": sum(r["status"] == "undecided" for r in rows),
            "decided_by_cover": sum(r.get("decided_by") == "cover" for r in rows),
            "seconds": round(time.time() - t0, 1)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--anchor", choices=F5.ANCHORS, default="o1")
    ap.add_argument("--k", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    ap.add_argument("--p1-lo", type=int, default=1)
    ap.add_argument("--p1-hi", type=int, default=63)
    ap.add_argument("--cover-cap", type=int, default=COVER_CAP)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    os.makedirs(args.out, exist_ok=True)
    res = []
    for k in args.k:
        s = run3(args.anchor, k, args.p1_lo, args.p1_hi, cover_cap=args.cover_cap)
        print(json.dumps({x: s[x] for x in s if x != "rows"}), flush=True)
        res.append(s)
    path = os.path.join(args.out, "family5_v3_%s.json" % args.anchor)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"version": __version__, "runs": res}, f, indent=1)
    return 0 if not any(s["candidates"] or s["undecided"] for s in res) else 1


if __name__ == "__main__":
    sys.exit(main())
