#!/usr/bin/env python3
"""Fixing the rerun estimate (owner's request, 28 November 2026: "go ahead with fixing the rerun estimate").

    python3 pipeline/rerun_estimate.py validate           # the committed test below; writes reports/rerun_estimate_numbers.json
    python3 pipeline/rerun_estimate.py smoke              # tiny sizes, checks that the code runs; prints no numbers
    python3 pipeline/rerun_estimate.py estimate --vignettes FILE --runs RUN[,RUN2] [--method E1]
                                                          # the estimate for any panel, for future rounds

RESULT (added after the run, 28 November 2026): E2 passed all three criteria and is adopted; `estimate` now defaults to
it. E0 undercounted by a factor of 1.71 (fails C1 and C2). E1 was 1.05 pooled but 1.51 on the pilot (fails C2 by
0.013). See reports/Rerun estimate fix.md.

This file was committed BEFORE any of its numbers were computed.

THE PROBLEM
  Every panel analysis since round 2b reports "expected authored score changes in a rerun". That is the number of
  authored pairs whose prediction score would move by more than 0.25 if the same panel design were run again. It is
  computed by resampling whole judges within each judge model (one repeat = the x and y judge of a model) and
  counting the pairs whose resampled score differs from the OBSERVED panel's score (estimator E0 below). A resample
  sits one draw of noise from the observed panel, while a real rerun sits two draws away (the observed panel's own
  noise and the rerun's). For a pair whose true gap is exactly at the 0.5 bar, a resample crosses back about 25% of
  the time and an independent rerun about 50% (simulation in reports/Pilot under the two-panel standard.md). Far from
  the bar the bias can go the other way.

  Real reruns so far, under the current rules (distance prediction score, two-thirds agreement):
    round 2b  27 authored pairs  E0 from panel 1 expected 1.6  real rerun changed 1
    round 2c  36                 E0 from panel 1 expected 1.0  real rerun changed 3
    pilot     20                 E0 from panel 1 expected 1.1  real rerun changed 2
    total                        3.7                           6
  (The pilot report of 28 November cited only rounds 2c and the pilot, "2.1 expected, 5 seen, about a 6% chance".
  Leaving out round 2b overstated the evidence. That is corrected whatever this test finds.)

CANDIDATE ESTIMATORS (all use the same judge-level resampling, n_inner = 400 interval resamples, current rules)
  E0  current: mean over R resamples r of #{authored p : |S_p(r) - S_p(O)| > 0.25}, where O is the observed panel.
  E1  paired resamples: mean over all pairs of distinct resamples (r_i, r_j) of #{p : |S_p(r_i) - S_p(r_j)| > 0.25}.
      This is the bootstrap analogue of what a rerun is: two independent panels from the same population. It is
      still expected to run low right at the bar (about 1/3 against 1/2), because the observed gap is on average
      farther from the bar than the true one.
  E2  E1 with an iterated-bootstrap bias correction: E2 = E1(O)^2 / mean_m E1(O*_m), where the O*_m are M2 resamples
      of O, each with its own E1 from R2 resamples. The ratio measures how far E1 falls short in the bootstrap world,
      where O plays the truth, and scales E1 up by it.

VALIDATION
  V1  Known-truth simulation, one per round (2b, 2c, pilot). The population is that round's two real panels pooled
      (10 judge units per model for round 2b, 20 for round 2c and the pilot). A "panel" draws k units per model with
      replacement (k = 5 for round 2b, 10 for the others, the real panel size).
        truth theta = mean over all pairs of P = 80 independent panel draws of #changes between them;
        each estimator is applied to M = 24 of those draws as the observed panel (R = 100; E2 with M2 = 10, R2 = 40);
        calibration ratio = theta / mean of the estimator over the 24.
  V2  The three real reruns. Each estimator is applied to each real panel alone (R = 300; E2 with M2 = 20, R2 = 60),
      giving each authored pair a change probability (E2 scales E1's probabilities by its ratio, capped at 1). The two
      panels of a round are averaged. The predicted total over the 83 authored pairs is compared with the 6 real
      changes, using the 90% central interval of the Poisson-binomial distribution of the total. V2 has little power,
      with 6 events, and is a sanity check, not the main test.

PASS MARK (fixed now)
  An estimator passes if:
    C1  V1, pooled over the three rounds: sum of theta / sum of mean estimates lies in [0.80, 1.25];
    C2  V1, each round on its own: the ratio lies in [0.67, 1.50];
    C3  V2: the 6 real changes lie inside the estimator's 90% interval (inclusive).
  Adopt the passing estimator whose pooled V1 ratio is closest to 1; on a tie within 0.05, the simpler one (E0, then
  E1, then E2). If none passes, nothing is adopted: E0 stays, and every rerun estimate carries the V1 ratios as a
  caveat.

IF ONE IS ADOPTED
  The committed analysis scripts and their numbers files stay as they are, as records. The round-2b, round-2c and
  pilot reports and METHODS get update notes with the adopted estimate, for each real panel and for the pooled panels
  (also computed here, for every candidate; V1 cannot test the pooled size, because its population is only the two
  panels, so that is disclosed). Future rounds use `estimate` with the adopted method. Only the "expected changes in
  a rerun" figure is in scope. First- and last-place shares are bootstrap support for the observed panel, and this
  test doesn't change them.

Seed 20261128 for everything; tasks get seeds derived from it, so the numbers don't depend on scheduling.
Standard library only; 4 worker processes.
"""
import argparse, json, multiprocessing as mp, os, random, statistics, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import score  # noqa: E402

OUT = os.path.join(ROOT, "reports", "rerun_estimate_numbers.json")
SEED = 20261128
N_INNER = 400
THRESH = 0.25
ROUNDS = {
    "round2b": {"vignettes": "round2/vignettes_b.json", "runs": ["round2b", "round2b-p2"], "out": ["out/round2b", "out/round2b_p2"]},
    "round2c": {"vignettes": "round2/vignettes_c.json", "runs": ["round2c", "round2c-p2"], "out": ["out/round2c", "out/round2c_p2"]},
    "pilot": {"vignettes": "vignettes.json", "runs": ["pilot-std", "pilot-std-p2"], "out": ["out/pilot_std", "out/pilot_std_p2"]},
}
C1 = (0.80, 1.25)
C2 = (0.67, 1.50)
DATA = {}


def load(vignettes, runs):
    V = {p["pair_id"]: p for p in json.load(open(os.path.join(ROOT, vignettes), encoding="utf-8"))["pairs"]}
    rows = score.load_judgments(os.path.join(ROOT, "judgments.csv"), ",".join(runs))
    units = {}
    for r in rows:
        units.setdefault((r["run_id"], r["judge_group"], r["repeat"]), {}).setdefault(r["pair_id"], {}).setdefault(r["version"], []).append(r["rating"])
    todo = sorted(p for p in V if V[p]["pair_type"] == "authored")
    return units, todo, V


def init(spec):
    for key, (vig, runs) in spec.items():
        DATA[key] = load(vig, runs)


def score_panel(task):
    key, panel, seed = task
    units, todo, V = DATA[key]
    rng = random.Random(seed)
    cells = {p: {"A": {}, "B": {}} for p in todo}
    for u in panel:
        g = u[1]
        for p in todo:
            for v, xs in units[u].get(p, {}).items():
                cells[p][v].setdefault(g, []).extend(xs)
    out = []
    for p in todo:
        es = score.effect_stats(cells[p], N_INNER, rng)
        out.append(score.prediction_score_distance(V[p]["prediction"], score.classify(es), es["effect"], V[p]["pair_type"])["score"])
    return out


def by_group(panel):
    g = {}
    for u in panel:
        g.setdefault(u[1], []).append(u)
    return g


def resample(panel, rng):
    out = []
    for g, us in sorted(by_group(panel).items()):
        out.extend(rng.choices(us, k=len(us)))
    return out


def draw(pop, k, rng):
    out = []
    for g, us in sorted(by_group(pop).items()):
        out.extend(rng.choices(us, k=k))
    return out


def changed(a, b):
    return [abs(x - y) > THRESH for x, y in zip(a, b)]


def e0(S_obs, S_res):
    n = len(S_res)
    per = [sum(changed(s, S_obs)[i] for s in S_res) / n for i in range(len(S_obs))]
    return sum(per), per


def e1(S_res):
    n = len(S_res)
    m = len(S_res[0])
    cnt = [0] * m
    npairs = 0
    for i in range(n):
        si = S_res[i]
        for j in range(i + 1, n):
            sj = S_res[j]
            npairs += 1
            for q in range(m):
                if abs(si[q] - sj[q]) > THRESH:
                    cnt[q] += 1
    per = [c / npairs for c in cnt]
    return sum(per), per


class Scorer:
    def __init__(self, pool, master):
        self.pool, self.master = pool, master

    def __call__(self, key, panels):
        tasks = [(key, p, self.master.randrange(2 ** 62)) for p in panels]
        return self.pool.map(score_panel, tasks, chunksize=max(1, len(tasks) // 64))


def estimators(key, O, R, M2, R2, sc, rng):
    """E0, E1, E2 (totals and per-pair probabilities) for observed panel O."""
    S_O = sc(key, [O])[0]
    res = [resample(O, rng) for _ in range(R)]
    S_res = sc(key, res)
    t0, p0 = e0(S_O, S_res)
    t1, p1 = e1(S_res)
    inner = []
    flat = []
    for j in range(M2):
        flat.extend(resample(res[j], rng) for _ in range(R2))
    S_flat = sc(key, flat) if flat else []
    for j in range(M2):
        inner.append(e1(S_flat[j * R2:(j + 1) * R2])[0])
    mi = statistics.mean(inner) if inner else 0.0
    ratio = (t1 / mi) if mi > 0 else 1.0
    t2 = t1 * ratio
    p2 = [min(1.0, x * ratio) for x in p1]
    return {"E0": t0, "E1": t1, "E2": t2}, {"E0": p0, "E1": p1, "E2": p2}, {"E2_ratio": ratio, "E1_inner_mean": mi}


def poisson_binomial(ps):
    dist = [1.0]
    for p in ps:
        new = [0.0] * (len(dist) + 1)
        for k, w in enumerate(dist):
            new[k] += w * (1 - p)
            new[k + 1] += w * p
        dist = new
    return dist


def interval90(ps):
    d = poisson_binomial(ps)
    c, lo, hi = 0.0, None, None
    for k, w in enumerate(d):
        c += w
        if lo is None and c >= 0.05:
            lo = k
        if hi is None and c >= 0.95:
            hi = k
    return lo, hi


def real_changes(key):
    import csv
    a, b = ROUNDS[key]["out"]
    A = {r["pair_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, a, "pair_scores.csv"), encoding="utf-8"))}
    B = {r["pair_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, b, "pair_scores.csv"), encoding="utf-8"))}
    return sorted(p for p in A if A[p]["pair_type"] == "authored" and abs(float(A[p]["prediction_score"]) - float(B[p]["prediction_score"])) > THRESH)


def validate(sizes, quiet=False):
    spec = {k: (v["vignettes"], v["runs"]) for k, v in ROUNDS.items()}
    master = random.Random(SEED)
    res = {"sizes": sizes, "n_inner": N_INNER, "threshold": THRESH, "seed": SEED, "criteria": {"C1": C1, "C2": C2, "C3": "real total inside the 90% interval"}}
    t0 = time.time()
    with mp.Pool(4, initializer=init, initargs=(spec,)) as pool:
        sc = Scorer(pool, master)
        init(spec)
        V1, V2, pooled = {}, {}, {}
        for key, cfg in ROUNDS.items():
            units, todo, _ = DATA[key]
            pop = sorted(units)
            k = len([u for u in pop if u[0] == cfg["runs"][0]]) // len({u[1] for u in pop})
            rng = random.Random(master.randrange(2 ** 62))
            # V1
            P, M, R, M2, R2 = sizes["V1"]
            panels = [draw(pop, k, rng) for _ in range(P)]
            S = sc(key, panels)
            theta = e1(S)[0]
            est = {"E0": [], "E1": [], "E2": []}
            for m in range(M):
                tot, _, _ = estimators(key, panels[m], R, M2, R2, sc, rng)
                for e in est:
                    est[e].append(tot[e])
            V1[key] = {"k_per_model": k, "theta": theta, "mean_estimate": {e: statistics.mean(v) for e, v in est.items()},
                       "ratio": {e: (theta / statistics.mean(v) if statistics.mean(v) > 0 else None) for e, v in est.items()}}
            # V2 and pooled
            R, M2, R2 = sizes["V2"]
            per_panel = []
            for run in cfg["runs"]:
                O = [u for u in pop if u[0] == run]
                tot, per, extra = estimators(key, O, R, M2, R2, sc, rng)
                per_panel.append({"run": run, "totals": tot, "per_pair": per, **extra})
            V2[key] = {"real_changes": real_changes(key), "panels": [{"run": x["run"], "totals": x["totals"], "E2_ratio": x["E2_ratio"]} for x in per_panel],
                       "per_pair_avg": {e: [statistics.mean(v) for v in zip(*[x["per_pair"][e] for x in per_panel])] for e in ("E0", "E1", "E2")},
                       "pairs": todo}
            tot, _, extra = estimators(key, pop, R, M2, R2, sc, rng)
            pooled[key] = {"totals": tot, **extra}
            if not quiet:
                print("%s done after %.0fs" % (key, time.time() - t0), flush=True)
    res["V1"], res["V2_by_round"], res["pooled_panels"] = V1, V2, pooled
    # criteria
    verdict = {}
    for e in ("E0", "E1", "E2"):
        th = sum(V1[k]["theta"] for k in V1)
        me = sum(V1[k]["mean_estimate"][e] for k in V1)
        pooled_ratio = th / me if me > 0 else None
        per_round = {k: V1[k]["ratio"][e] for k in V1}
        ps = [p for k in V2 for p in V2[k]["per_pair_avg"][e]]
        lo, hi = interval90(ps)
        real = sum(len(V2[k]["real_changes"]) for k in V2)
        c1 = pooled_ratio is not None and C1[0] <= pooled_ratio <= C1[1]
        c2 = all(r is not None and C2[0] <= r <= C2[1] for r in per_round.values())
        c3 = lo <= real <= hi
        verdict[e] = {"V1_pooled_ratio": pooled_ratio, "V1_ratio_by_round": per_round, "V2_predicted_total": sum(ps),
                      "V2_interval90": [lo, hi], "V2_real_total": real, "C1": c1, "C2": c2, "C3": c3, "passes": c1 and c2 and c3}
    passing = [e for e in ("E0", "E1", "E2") if verdict[e]["passes"]]
    adopted = None
    if passing:
        best = min(abs(verdict[e]["V1_pooled_ratio"] - 1) for e in passing)
        adopted = next(e for e in passing if abs(verdict[e]["V1_pooled_ratio"] - 1) <= best + 0.05)
    res["verdict"], res["adopted"] = verdict, adopted
    res["seconds"] = round(time.time() - t0)
    return res


def rnd(x):
    if isinstance(x, float):
        return round(x, 3)
    if isinstance(x, dict):
        return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rnd(v) for v in x]
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["validate", "smoke", "estimate"])
    ap.add_argument("--vignettes")
    ap.add_argument("--runs")
    ap.add_argument("--method", default="E2", choices=["E0", "E1", "E2"])
    a = ap.parse_args()
    if a.step == "smoke":
        validate({"V1": (4, 2, 3, 2, 3), "V2": (3, 2, 3)}, quiet=True)
        print("smoke test ran")
        return
    if a.step == "validate":
        res = rnd(validate({"V1": (80, 24, 100, 10, 40), "V2": (300, 20, 60)}))
        json.dump(res, open(OUT, "w"), indent=1)
        for e, v in res["verdict"].items():
            print(e, json.dumps(v))
        for k in res["V1"]:
            print("V1", k, json.dumps(res["V1"][k]))
        for k in res["V2_by_round"]:
            print("V2", k, json.dumps({"real": res["V2_by_round"][k]["real_changes"], "panels": res["V2_by_round"][k]["panels"]}))
        for k in res["pooled_panels"]:
            print("pooled", k, json.dumps(res["pooled_panels"][k]))
        print("adopted:", res["adopted"], "| wrote", os.path.relpath(OUT, ROOT))
        return
    spec = {"x": (a.vignettes, a.runs.split(","))}
    master = random.Random(SEED)
    with mp.Pool(4, initializer=init, initargs=(spec,)) as pool:
        init(spec)
        sc = Scorer(pool, master)
        O = sorted(DATA["x"][0])
        tot, _, extra = estimators("x", O, 300, 20 if a.method == "E2" else 0, 60, sc, random.Random(master.randrange(2 ** 62)))
    print(json.dumps(rnd({"method": a.method, "expected_authored_score_changes_in_a_rerun": tot[a.method], **({"E2_ratio": extra["E2_ratio"]} if a.method == "E2" else {})})))


if __name__ == "__main__":
    main()
