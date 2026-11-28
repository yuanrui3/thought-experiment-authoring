#!/usr/bin/env python3
"""Fixing the first- and last-place shares (owner's request, 28 November 2026: "go ahead with fixing the first-place
shares too").

    python3 pipeline/rank_estimate.py validate     # the committed test below; writes reports/rank_estimate_numbers.json
    python3 pipeline/rank_estimate.py smoke        # tiny sizes, checks that the code runs; prints no numbers

This file was committed BEFORE any of its numbers were computed.

THE PROBLEM
  Panel analyses report how often each author comes first (and last) across judge-level resamples of the observed
  panel: "Fable is first in 89% of resamples". Readers take that as the chance that the order would hold up. But a
  resample is centred on the observed panel, so the share answers a different question. In a simple normal model
  of two authors, the share of the observed leader is:
    - too high when the race is close: for an exact tie it averages 75%, while a rerun agrees only 50% of the time;
    - too low when the lead is clear: for a true lead of two standard deviations it averages 92%, while a rerun
      agrees 98% of the time.
  So the share is wrong in both directions, depending on the margin, and is not a rerun probability. The same flaw
  was found and fixed for the expected score changes (reports/Rerun estimate fix.md).

TARGET (fixed now)
  For the author ranked FIRST in an observed panel O, the probability that an independent rerun of the same panel
  design ranks the same author first; likewise for the author ranked LAST. "Rerun agreement on first / last place".
  Ranking statistic: the author's mean composite over its authored pairs. Under judge resampling only the prediction
  component moves; confounds, originality and comprehension are held at the round's pooled observed values (as in
  every committed analysis). This statistic is used for all three rounds, so it breaks the frequent exact ties of mean
  prediction scores. The format cap is ignored, as before.

CANDIDATE ESTIMATORS (judge-level resampling as in pipeline/rerun_estimate.py; n_inner = 400; current rules)
  F0  current: share of R resamples of O whose first (last) author is O's first (last) author.
  F1  paired resamples: share of pairs of distinct resamples that agree on the first (last) author. This is the
      analogue of E1, and estimates the average agreement over possible leaders, not the agreement for O's leader.
  F3  F0 with an iterated-bootstrap calibration on the disagreement scale, the analogue of E2, which was adopted for
      score changes. Take M2 resamples O*_m of O, and let L_m be O*_m's first (last) author. The bootstrap-world truth
      t_m is the share of O's other resamples with L_m first. The estimate f_m is the share of R2 resamples of O*_m
      with L_m first. With c = mean(1 - t_m) / mean(1 - f_m) (1 if the denominator is 0),
      F3 = 1 - min(1, c * (1 - F0)). A 100% share therefore stays 100%.

VALIDATION
  V1  Known-truth simulation per round (2b, 2c, pilot). The population is the round's two real panels pooled; a panel
      draws the real panel size of judge units per model with replacement (k = 5 for round 2b, 10 otherwise).
        - P = 80 independent panel draws.
        - For each of the first M = 40 of them as O: the truth is the share of the other 79 that put O's first (last)
          author first (last).
        - Each estimator is computed from O alone (R = 100; F3 with M2 = 10, R2 = 40).
  V2  The three real reruns: does panel 2 put the same author first, and last, as panel 1? That is 6 events. Each
      estimator, applied to each real panel alone (R = 300; F3 with M2 = 20, R2 = 60) and averaged over the round's
      two panels, gives each event a probability. The real number of agreements is compared with the 90% central
      interval of the Poisson-binomial total. With 6 events, this is only a sanity check.

PASS MARK (fixed now). An estimator passes if:
    C1  V1, pooled over the three rounds and both places: sum of true disagreement (1 - truth) / sum of estimated
        disagreement (1 - estimate) lies in [0.80, 1.25];
    C2  V1, each round on its own (first and last pooled): the same ratio lies in [0.67, 1.50];
    C3  V1, case by case: the root-mean-square error of estimate - truth over all 240 cases (3 rounds x 2 places x 40)
        is no larger than F0's;
    C4  V2: the real number of agreements lies inside the estimator's 90% interval.
  Adopt the passing estimator whose C1 ratio is closest to 1; on a tie within 0.05, the simpler one (F0, then F1,
  then F3). If none passes, nothing is adopted: shares stay as bootstrap support, relabelled as such, with the V1
  numbers as a caveat.

IF ONE IS ADOPTED
  The pilot's and rounds 2b and 2c's first- and last-place claims are re-reported as rerun agreement, computed here
  for each real panel and for the pooled panels, with update notes in their reports and METHODS. V1 cannot test the
  pooled size; that is disclosed.
  Out of scope: the summary score's 96.5% for Opus in round 2c also resamples the pairs themselves (the item level).
  That asks whether the author would win with other pairs like these, which no judge rerun can check. Its judge-level
  part has the same flaw, which will be said where it is cited.

Seed 20261129 for everything. Standard library only; 4 worker processes.
"""
import argparse, csv, json, os, random, statistics, sys, time
import multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import score  # noqa: E402
import rerun_estimate as rr  # noqa: E402

OUT = os.path.join(ROOT, "reports", "rank_estimate_numbers.json")
SEED = 20261129
POOLED_OUT = {"round2b": "out/round2b_pooled", "round2c": "out/round2c_pooled", "pilot": "out/pilot_std_pooled"}
C1 = (0.80, 1.25)
C2 = (0.67, 1.50)
W = 100 * score.RULES["weights"]["prediction"]


def fixed_parts(key, todo):
    X = {r["pair_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, POOLED_OUT[key], "pair_scores.csv"), encoding="utf-8"))}
    return [float(X[p]["composite"]) - W * float(X[p]["prediction_score"]) for p in todo], [X[p]["author_tier"] for p in todo]


def ranker(fixed, tiers):
    authors = sorted(set(tiers))
    idx = {a: [i for i, t in enumerate(tiers) if t == a] for a in authors}

    def rank(S):
        m = {a: statistics.mean(fixed[i] + W * S[i] for i in idx[a]) for a in authors}
        return max(authors, key=lambda a: m[a]), min(authors, key=lambda a: m[a]), m
    return rank


def estimators(key, O, R, M2, R2, sc, rng, rank):
    S_O = sc(key, [O])[0]
    obs = rank(S_O)[:2]
    res = [rr.resample(O, rng) for _ in range(R)]
    S_res = sc(key, res)
    lab = [rank(s)[:2] for s in S_res]
    flat = []
    for j in range(M2):
        flat.extend(rr.resample(res[j], rng) for _ in range(R2))
    S_flat = sc(key, flat) if flat else []
    lab_in = [rank(s)[:2] for s in S_flat]
    out = {}
    for w, place in enumerate(("first", "last")):
        f0 = sum(l[w] == obs[w] for l in lab) / R
        agree = npairs = 0
        for i in range(R):
            for j in range(i + 1, R):
                npairs += 1
                agree += lab[i][w] == lab[j][w]
        f1 = agree / npairs
        dt, df = [], []
        for m in range(M2):
            L = lab[m][w]
            dt.append(1 - sum(lab[i][w] == L for i in range(R) if i != m) / (R - 1))
            df.append(1 - sum(l[w] == L for l in lab_in[m * R2:(m + 1) * R2]) / R2)
        c = (statistics.mean(dt) / statistics.mean(df)) if (df and statistics.mean(df) > 0) else 1.0
        f3 = 1 - min(1.0, c * (1 - f0))
        out[place] = {"observed": obs[w], "F0": f0, "F1": f1, "F3": f3, "F3_c": c}
    return out, S_O


def validate(sizes, quiet=False):
    spec = {k: (v["vignettes"], v["runs"]) for k, v in rr.ROUNDS.items()}
    master = random.Random(SEED)
    res = {"sizes": sizes, "n_inner": rr.N_INNER, "seed": SEED, "statistic": "mean composite, prediction varying",
           "criteria": {"C1": C1, "C2": C2, "C3": "RMSE <= F0's", "C4": "real agreements inside the 90% interval"}}
    t0 = time.time()
    E = ("F0", "F1", "F3")
    with mp.Pool(4, initializer=rr.init, initargs=(spec,)) as pool:
        rr.init(spec)
        sc = rr.Scorer(pool, master)
        V1, V2, pooled, cases = {}, {}, {}, []
        for key, cfg in rr.ROUNDS.items():
            units, todo, _ = rr.DATA[key]
            fixed, tiers = fixed_parts(key, todo)
            rank = ranker(fixed, tiers)
            pop = sorted(units)
            k = len([u for u in pop if u[0] == cfg["runs"][0]]) // len({u[1] for u in pop})
            rng = random.Random(master.randrange(2 ** 62))
            P, M, R, M2, R2 = sizes["V1"]
            panels = [rr.draw(pop, k, rng) for _ in range(P)]
            labs = [rank(s)[:2] for s in sc(key, panels)]
            V1[key] = {"k_per_model": k, "first": [], "last": []}
            for m in range(M):
                est, _ = estimators(key, panels[m], R, M2, R2, sc, rng, rank)
                for w, place in enumerate(("first", "last")):
                    truth = sum(labs[j][w] == labs[m][w] for j in range(P) if j != m) / (P - 1)
                    row = {"observed": labs[m][w], "truth": truth, **{e: est[place][e] for e in E}}
                    V1[key][place].append(row)
                    cases.append({"round": key, "place": place, **row})
            for place in ("first", "last"):
                rows = V1[key][place]
                V1[key][place + "_summary"] = {"mean_truth": statistics.mean(r["truth"] for r in rows),
                                               **{"mean_" + e: statistics.mean(r[e] for r in rows) for e in E},
                                               "observed_leaders": {a: sum(r["observed"] == a for r in rows) for a in sorted(set(tiers))}}
            R, M2, R2 = sizes["V2"]
            per = {}
            for run in cfg["runs"]:
                O = [u for u in pop if u[0] == run]
                per[run], S_O = estimators(key, O, R, M2, R2, sc, rng, rank)
            r1, r2 = cfg["runs"]
            V2[key] = {p: {"panel1": per[r1][p]["observed"], "panel2": per[r2][p]["observed"],
                           "agree": per[r1][p]["observed"] == per[r2][p]["observed"],
                           **{e: statistics.mean([per[r1][p][e], per[r2][p][e]]) for e in E},
                           "by_panel": {r1: per[r1][p], r2: per[r2][p]}} for p in ("first", "last")}
            est, _ = estimators(key, pop, R, M2, R2, sc, rng, rank)
            pooled[key] = est
            if not quiet:
                print("%s done after %.0fs" % (key, time.time() - t0), flush=True)
    res["V1"], res["V2"], res["pooled_panels"] = V1, V2, pooled
    verdict = {}
    rmse0 = (statistics.mean((c["F0"] - c["truth"]) ** 2 for c in cases)) ** 0.5
    for e in E:
        def ratio(cs):
            est = sum(1 - c[e] for c in cs)
            return (sum(1 - c["truth"] for c in cs) / est) if est > 0 else None
        pooled_ratio = ratio(cases)
        by_round = {k: ratio([c for c in cases if c["round"] == k]) for k in V1}
        rmse = (statistics.mean((c[e] - c["truth"]) ** 2 for c in cases)) ** 0.5
        ps = [V2[k][p][e] for k in V2 for p in ("first", "last")]
        lo, hi = rr.interval90(ps)
        real = sum(V2[k][p]["agree"] for k in V2 for p in ("first", "last"))
        c1 = pooled_ratio is not None and C1[0] <= pooled_ratio <= C1[1]
        c2 = all(r is not None and C2[0] <= r <= C2[1] for r in by_round.values())
        c3 = rmse <= rmse0 + 1e-12
        c4 = lo <= real <= hi
        verdict[e] = {"V1_pooled_ratio": pooled_ratio, "V1_ratio_by_round": by_round, "V1_rmse": rmse, "V1_mean_bias": statistics.mean(c[e] - c["truth"] for c in cases),
                      "V2_expected_agreements": sum(ps), "V2_interval90": [lo, hi], "V2_real_agreements": real,
                      "C1": c1, "C2": c2, "C3": c3, "C4": c4, "passes": c1 and c2 and c3 and c4}
    passing = [e for e in E if verdict[e]["passes"]]
    adopted = None
    if passing:
        best = min(abs(verdict[e]["V1_pooled_ratio"] - 1) for e in passing)
        adopted = next(e for e in passing if abs(verdict[e]["V1_pooled_ratio"] - 1) <= best + 0.05)
    res["verdict"], res["adopted"], res["seconds"] = verdict, adopted, round(time.time() - t0)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["validate", "smoke"])
    a = ap.parse_args()
    if a.step == "smoke":
        validate({"V1": (4, 2, 3, 2, 3), "V2": (3, 2, 3)}, quiet=True)
        print("smoke test ran")
        return
    res = rr.rnd(validate({"V1": (80, 40, 100, 10, 40), "V2": (300, 20, 60)}))
    json.dump(res, open(OUT, "w"), indent=1)
    for e, v in res["verdict"].items():
        print(e, json.dumps(v))
    for k in res["V1"]:
        print("V1", k, json.dumps({p: res["V1"][k][p + "_summary"] for p in ("first", "last")}))
    for k in res["V2"]:
        print("V2", k, json.dumps({p: {x: res["V2"][k][p][x] for x in ("panel1", "panel2", "agree", "F0", "F1", "F3")} for p in ("first", "last")}))
    for k in res["pooled_panels"]:
        print("pooled", k, json.dumps(res["pooled_panels"][k]))
    print("adopted:", res["adopted"], "| wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
