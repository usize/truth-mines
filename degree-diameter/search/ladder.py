#!/usr/bin/env python3
"""Climb one cell of the bipartite table rung by rung until a whole window of sizes fails.

  ladder.py D K BEST [-j PAR] [-t SECONDS] [-g NGROUPS] [-w WINDOW] [-c CAP] [-seed S] [-tag T]

Starting from BEST (the largest order known so far for degree D, diameter K), try every shape
(even base size, cyclic group or one of NGROUPS catalogued groups) whose vertex count lies in
(BEST, BEST + WINDOW]. Each job is one run of lift -A through sweep_lift.run, so it is logged, checked
by verify/verify, and filed in results/ like any other. If any size in the window succeeds, BEST moves
to the largest success and the window moves up. If none does, stop and print the nearest misses.

The ladder is the outer loop made mechanical: the score decides, rung by rung, with no one watching.
"""
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("LIFT_BIN", "liftb")
import sweep_lift  # noqa: E402
from groups import groups_of_order  # noqa: E402


def arg(flag, default, cast=int):
    return cast(sys.argv[sys.argv.index(flag) + 1]) if flag in sys.argv else default


def main():
    d, k, best = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    par, secs, ngroups = arg("-j", 3), arg("-t", 90), arg("-g", 1)
    window, cap, seed, tag = arg("-w", 0), arg("-c", 6), arg("-seed", 1), arg("-tag", "LAD", str)
    code = sweep_lift.commit()
    os.makedirs(sweep_lift.TMP, exist_ok=True)
    tried = set()
    while True:
        w = window or max(6, math.ceil(0.025 * best))
        jobs = []
        for n in range(best + 1, best + w + 1):
            shapes = []
            for b in range(2, 25, 2):
                if n % b or not 3 <= n // b <= 128:
                    continue
                g = n // b
                for grp in [str(g)] + list(groups_of_order(g, ngroups)):
                    shapes.append((abs(b - 10), b, grp))
            for _, b, grp in sorted(shapes)[:cap]:
                if (n, b, grp) not in tried:
                    jobs.append((n, b, grp))
        if not jobs:
            print(f"ladder ({d},{k}): nothing left to try above {best}", flush=True)
            break
        for j in jobs:
            tried.add(j)
        print(f"ladder ({d},{k}): best {best}; trying {len(jobs)} shapes at {best + 1}..{best + w}", flush=True)

        def one(job):
            n, b, grp = job
            nm = grp.replace(":", "").replace(",", ".").replace("*", "x")
            extra = (f"-A -T 1.5 -E 1.5 -H 400 -h 1.5 -n 3000000 -J 2 -B 2 -L logs/climbs_{tag}.log "
                     f"-O states/{tag}_d{d}k{k}_b{b}_{nm if ':' in grp else 'cyc' + grp}_s{seed}.state")
            sweep_lift.run([f"{tag}{d}.{k}", str(d), str(b), grp, str(k), str(secs), "30000000", str(seed), extra], code)
            safe = (f"{tag}{d}.{k}_d{d}_b{b}_{nm}_k{k}_s{seed}" if ":" in grp else f"{tag}{d}.{k}_d{d}_b{b}_g{grp}_k{k}_s{seed}")
            return n if os.path.exists(os.path.join(sweep_lift.RESULTS, f"d{d}_k{k}_n{n}_{safe}.edges")) else 0

        with ThreadPoolExecutor(max_workers=par) as ex:
            found = [n for n in ex.map(one, jobs) if n]
        if not found:
            print(f"ladder ({d},{k}): STOPPED at {best}: no shape succeeded in {best + 1}..{best + w}", flush=True)
            break
        best = max(found)
        print(f"ladder ({d},{k}): reached {best}", flush=True)


if __name__ == "__main__":
    main()
