#!/usr/bin/env python3
"""Fixing the summary-score first- and last-place shares (owner's request, 28 November 2026: "go ahead with the
summary-score shares too").

    python3 pipeline/summary_rank_estimate.py validate   # the committed test below; writes reports/summary_rank_estimate_numbers.json
    python3 pipeline/summary_rank_estimate.py smoke      # tiny sizes, checks that the code runs; prints no numbers

This file was committed BEFORE any of its numbers were computed. It complements pipeline/rank_estimate.py (composite
ranks, same day), which was committed and running when this was written.

THE PROBLEM
  Round 2c's headline is the summary score (pipeline/summary_score.py: 0.5 x composite + 0.5 x shared-pool score).
  Its first-place share, "Opus is first in 96% of draws", counts draws that pair a judge-level resample with an
  item-level resample. The item level resamples pairs within each author x factor cell, and controls within their
  type. Like every resampling share, it is centred on the observed round, so it is not the chance that a
  replication puts the same author first. It can err either way (see pipeline/rank_estimate.py).

TWO TARGETS (fixed now), each for the author ranked FIRST and the author ranked LAST by summary score in a round O:
  J  Same pairs, new judges: the probability that an independent panel of the same design, judging the SAME pairs,
     ranks the same author first (last).
  F  New pairs, new judges: the probability that an independent replication of the round, where every author writes
     new pairs from the same population (same cells) judged by a new panel of the same design, ranks the same author
     first (last). This is what the current combined share is read as.
  The scoring is exactly pipeline/summary_score.py's. Under judge resampling, each authored pair's prediction score
  and so its composite move. Audits and comprehension stay at the pooled round's observed values, and pairs with a
  voided prediction or a format cap stay fixed. Every item's gap moves for the shared-pool score. The shared-pool
  predictions are the committed ones.

CANDIDATE ESTIMATORS (n_inner = 400; current rules)
  For J (judge resampling only, all observed pairs):
    J0  share of R judge resamples whose first (last) author is O's (the judge-level-only share);
    J1  share of pairs of resamples that agree;
    J3  J0 with the iterated-bootstrap calibration on the disagreement scale, as F3 in pipeline/rank_estimate.py.
  For F (combined draws: a judge resample paired with an item resample of O's pairs):
    F0  share of R combined draws whose first (last) author is O's. This is the current method (summary_score.py).
    F1  share of pairs of combined draws that agree;
    F3  F0 with the same iterated calibration. The second level resamples both judges and pairs.

VALIDATION (round 2c only: it is the only round with a summary score)
  V1  Known-truth simulation. The population is round 2c's two panels pooled (20 judge units per model) and its
      observed pairs, by cell (3 per author x factor cell; the controls by type).
        - A replication draws 10 judge units per model, with replacement (the real panel size). For F it also draws
          each cell's pairs with replacement.
        - There are P = 80 replications. For each of the first M = 40 as O, the truth is the share of the other 79
          that rank O's first (last) author first (last).
        - The estimators are computed from O alone (R = 100; J3 and F3 with M2 = 10, R2 = 40).
      With only 3 pairs per cell, the pair population is a coarse stand-in for each author's real range of pairs.
      Target F's simulation assumes the real population looks like the observed pairs.
  V2  For J only: round 2c's real rerun. Does panel 2 rank the same author first, and last, as panel 1? That is 2
      events, compared with the 90% interval of the estimator's Poisson-binomial total (R = 300; M2 = 20, R2 = 60).
      Target F has no real check, because no author has written a second set of round-2c pairs.

PASS MARK (fixed now), separately for J and F:
    C1  V1, first and last pooled: sum of true disagreement / sum of estimated disagreement lies in [0.80, 1.25];
        or, when that ratio is undefined or outside the band, the mean true and mean estimated disagreement differ
        by at most 0.02. This absolute floor is new here: with one round and a clear leader, both disagreements can
        be close to 0, and a ratio of two tiny numbers means nothing.
    C3  V1: the root-mean-square error of estimate - truth over the 80 cases (40 x 2 places) is no larger than that
        of J0 (for J) or F0 (for F).
    C4  for J only: the real agreements lie inside the 90% interval.
  Adopt, for each target, the passing estimator whose C1 ratio is closest to 1, with ties within 0.05 going to the
  simpler one (0, then 1, then 3). If the ratio is undefined, the one with the smaller absolute difference wins. If
  none passes, nothing is adopted for that target: the share is relabelled as resampling support, with the V1
  numbers as a caveat.

IF ADOPTED
  Round 2c's summary-score first- and last-place claims are re-reported for the pooled panel: target J as "the same
  pairs judged again" and target F as "a replication with new pairs". Update notes go in reports/Summary score.md,
  reports/More ratings per judge model.md, reports/Round 2c Fable joins.md and METHODS. V1 runs at single-panel
  size; the pooled numbers apply the method to 20 ratings per model and version, which V1 cannot test.

Seed 20261202. Standard library only; 4 worker processes.
"""
import argparse, json, multiprocessing as mp, os, random, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import score  # noqa: E402
import shared_pool  # noqa: E402
import rerun_estimate as rr  # noqa: E402

OUT = os.path.join(ROOT, "reports", "summary_rank_estimate_numbers.json")
SEED = 20261202
RUNS = ["round2c", "round2c-p2"]
RESULTS = "out/round2c_pooled/results.json"
VIGNETTES = "round2/vignettes_c.json"
MANIFEST = "pipeline/round2/shared_pool_manifest_c.json"
ANSWERS = "pipeline/round2/raw/shared_pool_c"
PROVENANCE = "pipeline/round2/raw/provenance_pool_c.json"
WEIGHTS = {"composite": 0.5, "shared_pool": 0.5}
C1 = (0.80, 1.25)
ABS_FLOOR = 0.02
D = {}


def load():
    res = json.load(open(os.path.join(ROOT, RESULTS)))
    P = {p["pair_id"]: p for p in res["pairs"]}
    V = shared_pool.load_pairs(os.path.join(ROOT, VIGNETTES))
    man = json.load(open(os.path.join(ROOT, MANIFEST)))
    prov = json.load(open(os.path.join(ROOT, PROVENANCE)))
    preds = {}
    for m, codes in man["models"].items():
        key = next((k for k in prov if k.endswith(":" + m)), None)
        assert key and prov[key].get("usable")
        ans = json.load(open(os.path.join(ROOT, ANSWERS, m + ".json")))["predictions"]
        preds[m] = {codes[x["pair"]]: float(x["gap"]) for x in ans}
    items = sorted(P)
    authored = [p for p in items if P[p]["pair_type"] == "authored"]
    tiers = sorted({P[p]["author_tier"] for p in authored})
    author = {p: (P[p]["author_tier"] if P[p]["pair_type"] == "authored" else None) for p in items}
    fixed = {p for p in authored if any(f.startswith("factor not realized") for f in P[p]["flags"]) or P[p]["format_problems"]}
    wpred = res["rules"]["weights"]["prediction"]
    rows = score.load_judgments(os.path.join(ROOT, "judgments.csv"), ",".join(RUNS))
    units = {}
    for r in rows:
        if r["pair_id"] in P:
            units.setdefault((r["run_id"], r["judge_group"], r["repeat"]), {}).setdefault(r["pair_id"], {}).setdefault(r["version"], []).append(r["rating"])
    strata = {}
    for p in items:
        k = ("authored", author[p], P[p]["factor_id"]) if author[p] else (P[p]["pair_type"],)
        strata.setdefault(k, []).append(p)
    stratum = {p: k for k, ids in strata.items() for p in ids}
    return {"P": P, "V": V, "preds": preds, "items": items, "authored": authored, "tiers": tiers, "author": author,
            "fixed": fixed, "wpred": wpred, "units": units, "strata": strata, "stratum": stratum}


def init():
    D.update(load())


def score_panel(task):
    """judge panel -> (composite per authored pair, gap per item)"""
    panel, seed = task
    P, V, units, items = D["P"], D["V"], D["units"], D["items"]
    rng = random.Random(seed)
    cells = {p: {"A": {}, "B": {}} for p in items}
    for u in panel:
        for p, vs in units[u].items():
            for v, xs in vs.items():
                cells[p][v].setdefault(u[1], []).extend(xs)
    comp, gap = {}, {}
    for p in items:
        if p in D["authored"] and p not in D["fixed"]:
            es = score.effect_stats(cells[p], rr.N_INNER, rng)
            new = score.prediction_score_distance(V[p]["prediction"], score.classify(es), es["effect"], V[p]["pair_type"])["score"]
            comp[p] = P[p]["composite"] + 100 * D["wpred"] * (new - P[p]["components"]["prediction"])
        elif p in D["authored"]:
            comp[p] = P[p]["composite"]
        gs = [g for g in cells[p]["A"] if g in cells[p]["B"]]
        gap[p] = statistics.mean(statistics.mean(cells[p]["A"][g]) - statistics.mean(cells[p]["B"][g]) for g in gs)
    return comp, gap


def rank(pick, scored):
    comp, gap = scored
    s = {}
    for t in D["tiers"]:
        own = [p for p in pick if D["author"][p] == t]
        oth = [p for p in pick if D["author"][p] != t]
        c = statistics.mean(comp[p] for p in own)
        sp = 100 * statistics.mean(max(0.0, 1 - abs(D["preds"][t][p] - gap[p]) / shared_pool.SCALE) for p in oth)
        s[t] = WEIGHTS["composite"] * c + WEIGHTS["shared_pool"] * sp
    return max(D["tiers"], key=lambda t: s[t]), min(D["tiers"], key=lambda t: s[t])


def item_draw(pick, rng):
    by = {}
    for p in pick:
        by.setdefault(D["stratum"][p], []).append(p)
    out = []
    for k in sorted(by):
        out.extend(rng.choices(by[k], k=len(by[k])))
    return out


class Scorer:
    def __init__(self, pool, master):
        self.pool, self.master = pool, master

    def __call__(self, panels):
        tasks = [(p, self.master.randrange(2 ** 62)) for p in panels]
        return self.pool.map(score_panel, tasks, chunksize=max(1, len(tasks) // 64))


def three(lab_obs, lab, lab_in, R, R2, M2):
    """0, 1, 3 estimators for first and last, from labels (first, last) of the draws."""
    out = {}
    for w, place in enumerate(("first", "last")):
        e0 = sum(l[w] == lab_obs[w] for l in lab) / R
        agree = npairs = 0
        for i in range(R):
            for j in range(i + 1, R):
                npairs += 1
                agree += lab[i][w] == lab[j][w]
        dt, df = [], []
        for m in range(M2):
            L = lab[m][w]
            dt.append(1 - sum(lab[i][w] == L for i in range(R) if i != m) / (R - 1))
            df.append(1 - sum(l[w] == L for l in lab_in[m]) / R2)
        c = (statistics.mean(dt) / statistics.mean(df)) if (df and statistics.mean(df) > 0) else 1.0
        out[place] = {"observed": lab_obs[w], "0": e0, "1": agree / npairs, "3": 1 - min(1.0, c * (1 - e0)), "c": c}
    return out


def estimators(J_O, I_O, R, M2, R2, sc, rng):
    full = D["items"]
    S_O = sc([J_O])[0]
    res = [rr.resample(J_O, rng) for _ in range(R)]
    S_res = sc(res)
    I_res = [item_draw(I_O, rng) for _ in range(R)]
    flat = []
    for m in range(M2):
        flat.extend(rr.resample(res[m], rng) for _ in range(R2))
    S_flat = sc(flat) if flat else []
    J = three(rank(full, S_O), [rank(full, s) for s in S_res],
              [[rank(full, s) for s in S_flat[m * R2:(m + 1) * R2]] for m in range(M2)], R, R2, M2)
    F = three(rank(I_O, S_O), [rank(I_res[i], S_res[i]) for i in range(R)],
              [[rank(item_draw(I_res[m], rng), s) for s in S_flat[m * R2:(m + 1) * R2]] for m in range(M2)], R, R2, M2)
    return {"J": J, "F": F}


def validate(sizes, quiet=False):
    master = random.Random(SEED)
    init()
    res = {"sizes": sizes, "n_inner": rr.N_INNER, "seed": SEED, "criteria": {"C1": C1, "C1_absolute_floor": ABS_FLOOR,
           "C3": "RMSE <= the 0 estimator's", "C4": "J only: real agreements inside the 90% interval"}}
    t0 = time.time()
    with mp.Pool(4, initializer=init) as pool:
        sc = Scorer(pool, master)
        rng = random.Random(master.randrange(2 ** 62))
        pop = sorted(D["units"])
        k = len([u for u in pop if u[0] == RUNS[0]]) // len({u[1] for u in pop})
        P_, M, R, M2, R2 = sizes["V1"]
        Js = [rr.draw(pop, k, rng) for _ in range(P_)]
        Is = [item_draw(D["items"], rng) for _ in range(P_)]
        S = sc(Js)
        truthlab = {"J": [rank(D["items"], s) for s in S], "F": [rank(Is[i], S[i]) for i in range(P_)]}
        cases = []
        for m in range(M):
            est = estimators(Js[m], Is[m], R, M2, R2, sc, rng)
            for tgt in ("J", "F"):
                for w, place in enumerate(("first", "last")):
                    lab = truthlab[tgt]
                    truth = sum(lab[j][w] == lab[m][w] for j in range(P_) if j != m) / (P_ - 1)
                    cases.append({"target": tgt, "place": place, "observed": lab[m][w], "truth": truth,
                                  **{e: est[tgt][place][e] for e in ("0", "1", "3")}})
        if not quiet:
            print("V1 done after %.0fs" % (time.time() - t0), flush=True)
        R, M2, R2 = sizes["V2"]
        real = {}
        for run in RUNS:
            O = [u for u in pop if u[0] == run]
            real[run] = estimators(O, D["items"], R, M2, R2, sc, rng)
        pooled = estimators(pop, D["items"], R, M2, R2, sc, rng)
        if not quiet:
            print("V2 and pooled done after %.0fs" % (time.time() - t0), flush=True)
    V2 = {p: {"panel1": real[RUNS[0]]["J"][p]["observed"], "panel2": real[RUNS[1]]["J"][p]["observed"],
              "agree": real[RUNS[0]]["J"][p]["observed"] == real[RUNS[1]]["J"][p]["observed"],
              **{e: statistics.mean([real[r]["J"][p][e] for r in RUNS]) for e in ("0", "1", "3")}} for p in ("first", "last")}
    verdict = {}
    for tgt in ("J", "F"):
        cs = [c for c in cases if c["target"] == tgt]
        rmse0 = statistics.mean((c["0"] - c["truth"]) ** 2 for c in cs) ** 0.5
        verdict[tgt] = {}
        for e in ("0", "1", "3"):
            td = statistics.mean(1 - c["truth"] for c in cs)
            ed = statistics.mean(1 - c[e] for c in cs)
            ratio = td / ed if ed > 0 else None
            c1 = (ratio is not None and C1[0] <= ratio <= C1[1]) or abs(td - ed) <= ABS_FLOOR
            rmse = statistics.mean((c[e] - c["truth"]) ** 2 for c in cs) ** 0.5
            c3 = rmse <= rmse0 + 1e-12
            v = {"V1_ratio": ratio, "V1_mean_true_disagreement": td, "V1_mean_estimated_disagreement": ed, "V1_rmse": rmse,
                 "C1": c1, "C3": c3}
            if tgt == "J":
                lo, hi = rr.interval90([V2[p][e] for p in ("first", "last")])
                n = sum(V2[p]["agree"] for p in ("first", "last"))
                v.update({"V2_interval90": [lo, hi], "V2_real_agreements": n, "C4": lo <= n <= hi})
            v["passes"] = c1 and c3 and v.get("C4", True)
            verdict[tgt][e] = v
    adopted = {}
    for tgt in ("J", "F"):
        passing = [e for e in ("0", "1", "3") if verdict[tgt][e]["passes"]]
        if not passing:
            adopted[tgt] = None
            continue
        def dist(e):
            r = verdict[tgt][e]["V1_ratio"]
            return abs(r - 1) if r is not None else abs(verdict[tgt][e]["V1_mean_true_disagreement"] - verdict[tgt][e]["V1_mean_estimated_disagreement"])
        best = min(dist(e) for e in passing)
        adopted[tgt] = tgt + next(e for e in passing if dist(e) <= best + 0.05)
    summ = {}
    for tgt in ("J", "F"):
        for place in ("first", "last"):
            cs = [c for c in cases if c["target"] == tgt and c["place"] == place]
            summ[tgt + "_" + place] = {"mean_truth": statistics.mean(c["truth"] for c in cs),
                                       **{"mean_" + tgt + e: statistics.mean(c[e] for c in cs) for e in ("0", "1", "3")},
                                       "observed": {a: sum(c["observed"] == a for c in cs) for a in D["tiers"]}}
    res.update({"V1_summary": summ, "V1_cases": cases, "V2_J": V2, "real_panels": real, "pooled_panel": pooled,
                "verdict": verdict, "adopted": adopted, "seconds": round(time.time() - t0)})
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
    for tgt, v in res["verdict"].items():
        for e, x in v.items():
            print(tgt + e, json.dumps(x))
    print("V1", json.dumps(res["V1_summary"]))
    print("V2 (J)", json.dumps(res["V2_J"]))
    print("pooled", json.dumps(res["pooled_panel"]))
    print("adopted:", res["adopted"], "| wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
