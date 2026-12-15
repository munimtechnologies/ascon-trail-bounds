# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc. (mv2@munimtech.com).
"""ascon_family5_sat2: the one-word record family of Ascon-p characteristics, split into
exact SAT "bands" by the weight of the round-3 output word v (ADDENDUM_FAM5_SAT_V2.md).

Why: ascon_family5_sat.py 0.1.0 ran Q2 (whole family, 5 rounds, <= 66) as one instance and
it did not finish (RESULTS_FAM5_SAT_V1.md; the job also got only ~20% of its CPU). The
family's round-3 output is non-zero only in row x4 (the word v), so the number of active
S-boxes in round 3 is the weight of v, and the bands "wt(v) in [lo, hi]" partition the
family exactly (wt(v) = 0 forces the zero trail, which the symmetry unit clause excludes).
Each band is its own instance with its own wall-clock timeout, so one hard band cannot
starve the rest, and every finished band is a solver result on its own.

usage: python ascon_family5_sat2.py --out OUT_DIR [--tasks BC1 B5 ...] [--lanes 4]
                                    [--task-minutes 120]

Requires python-sat. Every SAT answer is decoded and re-checked by ascon_model.check_trail.
UNSAT is a solver result, not a checked certificate. Each instance is written as DIMACS.
"""

import argparse
import importlib.util
import json
import multiprocessing as mp
import os
import platform
import sys
import time

__version__ = "0.2.0"

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load("ascon_family5_sat")
AM = S.AM
F5 = S.F5

# (name, rounds, bound, lo, hi, expect)
CALIBRATION = {
    "BC1": dict(rounds=5, bound=67, lo=9, hi=9, expect="SAT"),     # the record has wt(v) = 9
    "BC2": dict(rounds=4, bound=41, lo=9, hi=9, expect="SAT"),
    "BC3": dict(rounds=5, bound=66, lo=5, hi=5, expect="UNSAT"),   # landed exhaustive tests: v weight 5 needs >= 67
}
BAND_EDGES = [(1, 4)] + [(k, k) for k in range(5, 21)] + [(21, 25), (26, 32), (33, 64)]
BANDS = {"B%d" % lo if lo == hi else "B%d-%d" % (lo, hi): dict(rounds=5, bound=66, lo=lo, hi=hi)
         for lo, hi in BAND_EDGES}
TASKS = dict(CALIBRATION)
TASKS.update(BANDS)


def band_partition_ok(edges=BAND_EDGES):
    """True iff the bands cover wt(v) = 1..64 exactly once."""
    seen = []
    for lo, hi in edges:
        seen.extend(range(lo, hi + 1))
    return sorted(seen) == list(range(1, 65))


def band_cnf(rounds, bound, lo, hi):
    """family_cnf plus lo <= wt(v) <= hi, v = round-3 output row x4."""
    m, clauses, nv = S.family_cnf(rounds, bound)
    lits = [m.y[2][4][j] for j in range(64)]
    nxt = nv + 1
    if hi < 64:
        card, nxt = AM.seq_counter_atmost(lits, hi, nxt)
        clauses.extend(card)
    if lo > 0:
        card, nxt = AM.seq_counter_atmost([-l for l in lits], 64 - lo, nxt)
        clauses.extend(card)
    return m, clauses, nxt - 1


def run_band(name, solver_name, out_dir, path):
    from pysat.solvers import Solver
    spec = TASKS[name]
    t0 = time.time()
    model, clauses, nvars = band_cnf(spec["rounds"], spec["bound"], spec["lo"], spec["hi"])
    rec = {"task": name, "rounds": spec["rounds"], "bound": spec["bound"], "wt_v_lo": spec["lo"],
           "wt_v_hi": spec["hi"], "expect": spec.get("expect"), "solver": solver_name,
           "n_vars": nvars, "n_clauses": len(clauses), "build_seconds": round(time.time() - t0, 2)}
    cnf = os.path.join(out_dir, "cnf", "band_%s_%dr_le%d.cnf.gz" % (name, spec["rounds"], spec["bound"]))
    AM.write_dimacs(cnf, clauses, nvars, "Ascon-p record family band %s: %d rounds, <= %d active, "
                    "%d <= wt(v) <= %d. ascon_model %s, ascon_family5_sat2 %s"
                    % (name, spec["rounds"], spec["bound"], spec["lo"], spec["hi"], AM.__version__, __version__))
    rec["dimacs"] = os.path.relpath(cnf, out_dir)
    t1 = time.time()
    with Solver(name=solver_name, bootstrap_with=clauses) as s:
        sat = s.solve()
        rec["solve_seconds"] = round(time.time() - t1, 2)
        try:
            rec["solver_stats"] = s.accum_stats()
        except Exception:
            pass
        if sat:
            trail = model.decode(s.get_model())
            counts = AM.check_trail(trail)
            o1, o4, v, z = S.family_words(trail)
            rec.update({"status": "SAT", "round_counts": counts, "total_active": sum(counts),
                        "v": "%016x" % v, "wt_v": F5.popcount(v), "trail": AM.trail_to_hex(trail)})
            if sum(counts) > spec["bound"] or not (spec["lo"] <= F5.popcount(v) <= spec["hi"]):
                rec["status"] = "ERROR"
                rec["error"] = "decoded trail violates bound or band: model/decoder mismatch"
        else:
            rec["status"] = "UNSAT"
    if spec.get("expect") is not None:
        rec["expected_held"] = rec["status"] == spec["expect"]
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")
        f.flush()
        os.fsync(f.fileno())


def lane_worker(ctx, tasks, solver_name, out_dir, path, task_seconds):
    for name in tasks:
        p = ctx.Process(target=run_band, args=(name, solver_name, out_dir, path))
        t0 = time.time()
        p.start()
        p.join(task_seconds)
        if p.is_alive():
            p.terminate()
            p.join(10)
            rec = {"task": name, "status": "TIMEOUT", "timeout_seconds": task_seconds,
                   "wt_v_lo": TASKS[name]["lo"], "wt_v_hi": TASKS[name]["hi"]}
        elif p.exitcode not in (0, None):
            rec = {"task": name, "status": "ERROR", "error": "worker exit code %s" % p.exitcode}
        else:
            continue
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())


def deal(tasks, lanes):
    """Round-robin the task list over lanes (calibration first)."""
    out = [[] for _ in range(max(1, lanes))]
    for i, t in enumerate(tasks):
        out[i % len(out)].append(t)
    return [l for l in out if l]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--tasks", nargs="*", default=None)
    ap.add_argument("--lanes", type=int, default=4)
    ap.add_argument("--task-minutes", type=float, default=120.0)
    ap.add_argument("--minutes", type=float, default=720.0, help="whole-run wall budget")
    args = ap.parse_args(argv)
    os.makedirs(os.path.join(args.out, "cnf"), exist_ok=True)
    path = os.path.join(args.out, "results2.jsonl")
    open(path, "a").close()
    names = args.tasks if args.tasks else list(TASKS)
    for n in names:
        if n not in TASKS:
            raise SystemExit("unknown task %s" % n)
    started = time.time()
    AM.sbox_cnf()
    solver_name = S.pick_solver()
    ctx = mp.get_context("fork") if hasattr(os, "fork") else mp.get_context("spawn")
    lanes = deal(names, args.lanes)
    procs = [ctx.Process(target=lane_worker, args=(ctx, l, solver_name, args.out, path,
                                                    args.task_minutes * 60)) for l in lanes]
    for p in procs:
        p.start()
    deadline = started + args.minutes * 60
    for p in procs:
        p.join(max(0.0, deadline - time.time()))
    for p in procs:
        if p.is_alive():
            p.terminate()
            p.join(10)
    res = {}
    with open(path) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                res[r["task"]] = r
    summary = {"ascon_family5_sat2_version": __version__, "ascon_model_version": AM.__version__,
               "solver": solver_name, "python": sys.version.split()[0], "node": platform.node(),
               "wall_minutes_used": round((time.time() - started) / 60, 1), "task_minutes": args.task_minutes,
               "lanes": lanes,
               "tasks": [{k: v for k, v in res[n].items() if k != "trail"} for n in names if n in res],
               "not_finished": [n for n in names if n not in res]}
    with open(os.path.join(args.out, "summary2.json"), "w") as f:
        json.dump(summary, f, indent=2)
    trails = {n: r["trail"] for n, r in res.items() if r.get("trail")}
    with open(os.path.join(args.out, "trails2.json"), "w") as f:
        json.dump(trails, f, indent=1)
    print(json.dumps({n: res[n].get("status") for n in names if n in res}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
