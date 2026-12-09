# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in the name of MV2 of Munim, Inc. (mv2@munimtech.com).
"""ascon_family5_sat: the one-word record family of Ascon-p differential characteristics
as one exact SAT instance per question (ADDENDUM_FAM5_SAT_V1.md).

The family (Sotomayor 2026; PREREG_FAM5_V1.md): the round-2 S-box output is non-zero
only in rows x1 and x4, the round-3 S-box output only in row x4. Everything else (round
1 in front, round 5 behind, the words themselves) is left to the solver. The CNF is
ascon_model.TrailModel plus unit clauses for the forced-zero rows, a cardinality
constraint on the active S-boxes and, optionally, one on the weight of an anchor word.

usage: python ascon_family5_sat.py --out OUT_DIR [--minutes 540] [--tasks Q2 Q3]
                                   [--lanes 3] [--proof]

Requires python-sat (pip install python-sat). Every SAT answer is decoded and re-checked
by ascon_model.check_trail (no formula involved). UNSAT is a solver result ("solver
UNSAT"); with --proof the DRUP proof of the preferred solver is saved when it is
supported, for an external checker. Each instance is written as DIMACS (.cnf.gz).
"""

import argparse
import importlib.util
import json
import multiprocessing as mp
import os
import platform
import sys
import time

__version__ = "0.1.0"

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AM = _load("ascon_model")
F5 = _load("ascon_family5")

RECORD_V = 0x0004100048304081
SOLVER_PREFERENCE = ("cadical195", "cadical153", "glucose4", "minisat22")

# anchor word -> (array, round index, row): o1, o4 are round-2 output rows x1, x4;
# v is the round-3 output row x4; z is the round-4 input row x4.
ANCHOR_ROW = {"o1": ("y", 1, 1), "o4": ("y", 1, 4), "v": ("y", 2, 4), "z": ("x", 3, 4)}

TASKS = {
    "C1": dict(rounds=5, bound=67, fix_v=RECORD_V, expect="SAT", expect_counts=[14, 11, 9, 7, 26]),
    "C2": dict(rounds=5, bound=66, fix_v=RECORD_V, expect="UNSAT"),
    "C3": dict(rounds=4, bound=41, fix_v=RECORD_V, expect="SAT", expect_counts=[14, 11, 9, 7]),
    "C4": dict(rounds=4, bound=40, fix_v=RECORD_V, expect="UNSAT"),
    "C5": dict(rounds=4, bound=40, anchor="o4", anchor_max=5, expect="UNSAT"),
    "C6": dict(rounds=5, bound=66, anchor="o4", anchor_max=5, expect="UNSAT"),
    "Q1": dict(rounds=4, bound=40),
    "Q2": dict(rounds=5, bound=66),
    "Q3": dict(rounds=5, bound=66, anchor="o1", anchor_max=4),
    "Q4": dict(rounds=5, bound=66, anchor="v", anchor_max=4),
    "Q5": dict(rounds=4, bound=40, anchor="o1", anchor_max=4),
    "Q6": dict(rounds=4, bound=40, anchor="v", anchor_max=4),
    "Q7": dict(rounds=5, bound=67, expect="SAT"),
}
CALIBRATION = ("C1", "C2", "C3", "C4", "C5", "C6")
DEFAULT_LANES = (("C1", "C2", "C3", "C4", "Q1"),
                 ("Q2",),
                 ("C5", "C6", "Q3", "Q4", "Q5", "Q6", "Q7"))


def family_cnf(rounds, bound, fix_v=None, anchor=None, anchor_max=None):
    """(model, clauses, nvars): satisfiable iff a `rounds`-round characteristic of the
    one-word record family with at most `bound` active S-boxes exists (and, if given,
    with round-3 output row x4 == fix_v, or with the anchor word of weight <= anchor_max)."""
    if rounds < 4:
        raise ValueError("the family needs at least 4 rounds")
    m = AM.TrailModel(rounds)
    clauses = [list(c) for c in m.clauses]
    for i in (0, 2, 3):                 # round-2 output: rows x1 and x4 only
        for j in range(64):
            clauses.append([-m.y[1][i][j]])
    for i in (0, 1, 2, 3):              # round-3 output: row x4 only
        for j in range(64):
            clauses.append([-m.y[2][i][j]])
    if fix_v is None:
        clauses.append([m.act[1][0]])   # rotational symmetry; excludes the zero trail
    else:
        for j in range(64):
            var = m.y[2][4][j]
            clauses.append([var if (fix_v >> j) & 1 else -var])
    nxt = m.nv + 1
    card, nxt = AM.seq_counter_atmost(m.active_vars(), bound, nxt)
    clauses.extend(card)
    if anchor is not None:
        arr, r, i = ANCHOR_ROW[anchor]
        rows = m.y if arr == "y" else m.x
        lits = [rows[r][i][j] for j in range(64)]
        card, nxt = AM.seq_counter_atmost(lits, anchor_max, nxt)
        clauses.extend(card)
    return m, clauses, nxt - 1


def family_words(trail):
    """(o1, o4, v, z) read off a decoded trail, after checking the family shape."""
    y2 = trail[1][1]
    y3 = trail[2][1]
    if y2[0] or y2[2] or y2[3] or y3[0] or y3[1] or y3[2] or y3[3]:
        raise AssertionError("decoded trail is not in the family")
    v = y3[4]
    z, _v, o4, o1, _s1 = F5.words_from_v(v)
    if (y2[1], y2[4]) != (o1, o4) or trail[3][0][4] != z:
        raise AssertionError("decoded trail words disagree with the family map")
    return o1, o4, v, z


def pick_solver():
    from pysat.solvers import Solver
    for name in SOLVER_PREFERENCE:
        try:
            s = Solver(name=name)
            s.delete()
            return name
        except Exception:
            continue
    raise RuntimeError("no SAT solver available in pysat")


def run_task(name, solver_name, out_dir, want_proof):
    from pysat.solvers import Solver
    spec = TASKS[name]
    t0 = time.time()
    model, clauses, nvars = family_cnf(spec["rounds"], spec["bound"], spec.get("fix_v"),
                                       spec.get("anchor"), spec.get("anchor_max"))
    rec = {"task": name, "rounds": spec["rounds"], "bound": spec["bound"],
           "fix_v": ("%016x" % spec["fix_v"]) if spec.get("fix_v") is not None else None,
           "anchor": spec.get("anchor"), "anchor_max": spec.get("anchor_max"),
           "expect": spec.get("expect"), "solver": solver_name,
           "n_vars": nvars, "n_clauses": len(clauses),
           "build_seconds": round(time.time() - t0, 2)}
    path = os.path.join(out_dir, "cnf", "family_%s_%dr_le%d.cnf.gz" % (name, spec["rounds"], spec["bound"]))
    AM.write_dimacs(path, clauses, nvars,
                    "Ascon-p one-word record family, task %s: %d rounds, <= %d active S-boxes, "
                    "fix_v=%s anchor=%s<=%s. ascon_model %s, ascon_family5_sat %s"
                    % (name, spec["rounds"], spec["bound"], rec["fix_v"], spec.get("anchor"),
                       spec.get("anchor_max"), AM.__version__, __version__))
    rec["dimacs"] = os.path.relpath(path, out_dir)
    t1 = time.time()
    proof_on = False
    try:
        if want_proof:
            s = Solver(name=solver_name, bootstrap_with=clauses, with_proof=True)
            proof_on = True
        else:
            s = Solver(name=solver_name, bootstrap_with=clauses)
    except Exception:
        s = Solver(name=solver_name, bootstrap_with=clauses)
    with s:
        sat = s.solve()
        rec["solve_seconds"] = round(time.time() - t1, 2)
        try:
            rec["solver_stats"] = s.accum_stats()
        except Exception:
            pass
        if sat:
            trail = model.decode(s.get_model())
            counts = AM.check_trail(trail)          # raises if the trail is invalid
            o1, o4, v, z = family_words(trail)
            rec.update({"status": "SAT", "round_counts": counts, "total_active": sum(counts),
                        "v": "%016x" % v, "weights": {"o1": F5.popcount(o1), "o4": F5.popcount(o4),
                                                      "v": F5.popcount(v), "z": F5.popcount(z)},
                        "trail": AM.trail_to_hex(trail)})
            if sum(counts) > spec["bound"]:
                rec["status"] = "ERROR"
                rec["error"] = "decoded trail exceeds bound: model/decoder mismatch"
        else:
            rec["status"] = "UNSAT"
            if proof_on:
                try:
                    proof = s.get_proof()
                    ppath = os.path.join(out_dir, "proofs", "family_%s.drup" % name)
                    os.makedirs(os.path.dirname(ppath), exist_ok=True)
                    with open(ppath, "w") as f:
                        f.write("\n".join(proof) + "\n")
                    rec["proof"] = os.path.relpath(ppath, out_dir)
                except Exception as e:
                    rec["proof_error"] = repr(e)
    if spec.get("expect") is not None:
        held = rec["status"] == spec["expect"]
        if held and spec.get("expect_counts") is not None:
            held = rec.get("round_counts") == spec["expect_counts"]
        rec["expected_held"] = held
    return rec


def lane_worker(tasks, solver_name, out_dir, path, want_proof):
    for name in tasks:
        try:
            rec = run_task(name, solver_name, out_dir, want_proof)
        except Exception as e:     # recorded, never hidden
            rec = {"task": name, "status": "ERROR", "error": repr(e)}
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())


def verdict(name, rec):
    st = rec.get("status", "TIMEOUT")
    spec = TASKS[name]
    if name in CALIBRATION:
        return "held" if rec.get("expected_held") else "FAILED (%s)" % st
    if st == "UNSAT":
        return ("solver UNSAT: no family member with <= %d active S-boxes over %d rounds%s"
                % (spec["bound"], spec["rounds"],
                   " (anchor %s weight <= %d)" % (spec["anchor"], spec["anchor_max"]) if spec.get("anchor") else ""))
    if st == "SAT":
        return ("SAT, check_trail-verified trail with %s active S-boxes (%s)"
                % (rec.get("total_active"), "-".join(str(c) for c in rec.get("round_counts", []))))
    return "inconclusive (%s)" % st


def grade(res):
    cal = {n: res.get(n, {}).get("expected_held", False) for n in CALIBRATION}
    ok = all(cal.values())
    rows = []
    for name in TASKS:
        rec = res.get(name, {"status": "TIMEOUT"})
        v = verdict(name, rec)
        if name not in CALIBRATION and not ok:
            v = "NOT GRADED: calibration failed (%s)" % v
        rows.append({"task": name, "status": rec.get("status", "TIMEOUT"), "verdict": v,
                     "solve_seconds": rec.get("solve_seconds")})
    return {"model_calibrated": ok, "calibration": cal, "rows": rows}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--minutes", type=float, default=540.0)
    ap.add_argument("--tasks", nargs="*", default=None, help="run only these tasks, one lane")
    ap.add_argument("--lanes", type=int, default=len(DEFAULT_LANES))
    ap.add_argument("--proof", action="store_true")
    args = ap.parse_args(argv)
    os.makedirs(os.path.join(args.out, "cnf"), exist_ok=True)
    path = os.path.join(args.out, "results.jsonl")
    open(path, "w").close()

    lanes = DEFAULT_LANES[:max(1, args.lanes)] if args.tasks is None else (tuple(args.tasks),)
    if args.tasks is None and args.lanes < len(DEFAULT_LANES):
        rest = [n for lane in DEFAULT_LANES[args.lanes:] for n in lane]
        lanes = tuple(lanes[:-1]) + (tuple(lanes[-1]) + tuple(rest),)
    started = time.time()
    AM.sbox_cnf()
    solver_name = pick_solver()
    try:
        from importlib.metadata import version
        pysat_version = version("python-sat")
    except Exception:
        pysat_version = "unknown"

    ctx = mp.get_context("fork") if hasattr(os, "fork") else mp.get_context("spawn")
    procs = [ctx.Process(target=lane_worker, args=(lane, solver_name, args.out, path, args.proof))
             for lane in lanes]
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
            line = line.strip()
            if line:
                rec = json.loads(line)
                res[rec["task"]] = rec
    summary = {
        "ascon_model_version": AM.__version__,
        "ascon_family5_sat_version": __version__,
        "solver": solver_name, "pysat_version": pysat_version,
        "python": sys.version.split()[0], "machine": platform.machine(), "node": platform.node(),
        "lanes": lanes, "wall_minutes_budget": args.minutes,
        "wall_minutes_used": round((time.time() - started) / 60, 1),
        "tasks": [{k: v for k, v in res[n].items() if k != "trail"} for n in TASKS if n in res],
        "grade": grade(res),
    }
    with open(os.path.join(args.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    trails = {n: rec["trail"] for n, rec in res.items() if rec.get("trail")}
    with open(os.path.join(args.out, "trails.json"), "w") as f:
        json.dump(trails, f, indent=1)
    print(json.dumps(summary["grade"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
