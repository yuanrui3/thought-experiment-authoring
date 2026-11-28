#!/usr/bin/env python3
"""The pilot brought up to the two-panel standard (owner's request, 28 November 2026).

    python3 pipeline/analyse_pilot_standard.py

This file, with the two panels' manifests (pipeline/round2/judge_batches_p.json, seed 20261130, run pilot-std;
pipeline/round2/judge_batches_p_p2.json, seed 20261201, run pilot-std-p2), was committed BEFORE any of the judges ran.

DESIGN
  The pilot's 30 items (20 authored pairs, 5 classic controls, 5 null controls; vignettes.json), judged by two
  independent panels of the round-2c design. Each panel has 80 persona judges: Fable, Opus, Sonnet and Haiku x 10
  repeats x 2 arms, every judge seeing one version of every item in its own random order, and new personas from the
  panel's own seed. The round-2c judge prompt and delivery are used, not the pilot's original ones. The pilot's own
  audits (run main) are kept. Pooled: 20 ratings per model and version.

Score first (current rules, two-thirds = 3 of 4 with four judge models):
    python3 score.py --run pilot-std              --audit-run main --out out/pilot_std        --no-report
    python3 score.py --run pilot-std-p2           --audit-run main --out out/pilot_std_p2     --no-report
    python3 score.py --run pilot-std,pilot-std-p2 --audit-run main --out out/pilot_std_pooled --no-report

WHAT IS REPORTED (no pass mark: this applies the standard, it doesn't test it)
  1. Authors: composite and prediction score on the pooled standard panel, against panel 1, panel 2, the published
     panel (plain judges, 5 ratings per model and version) and the persona panel of 22-26 November (5 ratings, the
     pilot's original delivery).
  2. Verdicts that differ between the pooled standard panel and the published one, and between it and the persona one.
  3. Panel 1 against panel 2: effect correlation, mean absolute difference, noise ratio, verdict changes, authored
     prediction scores that change by more than 0.25.
  4. Judge-level resampling of each panel alone and of the pooled panel (300 resamples): expected authored score
     changes in a rerun, the spread of each author's mean composite, how often each author is first and last.
  5. Controls: classic controls reproduced, null controls confirmed.

FIXED IN ADVANCE
  The pilot's headline numbers become the pooled standard panel's, as for round 2c. results.html stays the record of
  the original publication, because its hand-written commentary describes the original panel; the README, METHODS and
  a short note in commentary.json point to the standard-panel numbers.

Writes reports/pilot_standard_numbers.json.
"""
import csv, json, os, random, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import score  # noqa: E402

OUT = os.path.join(ROOT, "reports", "pilot_standard_numbers.json")
PANELS = {"published": "out", "persona": "out/persona", "panel1": "out/pilot_std", "panel2": "out/pilot_std_p2", "pooled": "out/pilot_std_pooled"}


def read(d):
    return {r["pair_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, d, "pair_scores.csv"), encoding="utf-8"))}


def f(x):
    return float(x)


def se(r):
    return (f(r["ci_high"]) - f(r["ci_low"])) / (2 * 1.96)


def resample(runs, V, todo, comps, wpred, n_outer, n_inner, rng):
    rows = score.load_judgments(os.path.join(ROOT, "judgments.csv"), ",".join(runs))
    units = {}
    for r in rows:
        units.setdefault((r["run_id"], r["judge_group"], r["repeat"]), {}).setdefault(r["pair_id"], {}).setdefault(r["version"], []).append(r["rating"])
    groups = sorted({u[1] for u in units})
    sims = {p: [] for p in todo}
    for _ in range(n_outer):
        cells = {p: {"A": {}, "B": {}} for p in todo}
        for g in groups:
            pool = [u for u in units if u[1] == g]
            for u in rng.choices(pool, k=len(pool)):
                for p in todo:
                    for v, xs in units[u].get(p, {}).items():
                        cells[p][v].setdefault(g, []).extend(xs)
        for p in todo:
            es = score.effect_stats(cells[p], n_inner, rng)
            sims[p].append(score.prediction_score_distance(V[p]["prediction"], score.classify(es), es["effect"], V[p]["pair_type"])["score"])
    return sims


def main(n_outer=300, n_inner=400, seed=20261128):
    X = {k: read(d) for k, d in PANELS.items()}
    P = X["pooled"]
    ids = sorted(P)
    authored = [p for p in ids if P[p]["pair_type"] == "authored"]
    tiers = sorted({P[p]["author_tier"] for p in authored})
    res = {"panels": PANELS}

    # 1. authors
    res["authors"] = {t: {k: {"composite": round(statistics.mean(f(X[k][p]["composite"]) for p in authored if X[k][p]["author_tier"] == t), 1),
                              "prediction": round(statistics.mean(f(X[k][p]["prediction_score"]) for p in authored if X[k][p]["author_tier"] == t), 3)}
                          for k in PANELS} for t in tiers}
    res["order_by_composite"] = {k: " > ".join(sorted(tiers, key=lambda t: -res["authors"][t][k]["composite"])) for k in PANELS}

    # 2. verdicts against the earlier panels
    def vdiff(a, b):
        return [{"pair": p, "type": P[p]["pair_type"], a: X[a][p]["observed_direction"] + "/" + X[a][p]["observed_size"] + " (%+.2f)" % f(X[a][p]["effect"]),
                 b: X[b][p]["observed_direction"] + "/" + X[b][p]["observed_size"] + " (%+.2f)" % f(X[b][p]["effect"])}
                for p in ids if X[a][p]["observed_direction"] != X[b][p]["observed_direction"] or X[a][p]["observed_size"] != X[b][p]["observed_size"]]
    res["verdicts_pooled_vs_published"] = vdiff("published", "pooled")
    res["verdicts_pooled_vs_persona"] = vdiff("persona", "pooled")
    res["effect_correlation_pooled_vs"] = {k: round(statistics.correlation([f(X[k][p]["effect"]) for p in ids], [f(P[p]["effect"]) for p in ids]), 3)
                                           for k in ("published", "persona")}

    # 3. panel 1 against panel 2
    A, B = X["panel1"], X["panel2"]
    d2 = [(f(A[p]["effect"]) - f(B[p]["effect"])) ** 2 for p in ids]
    s2 = [se(A[p]) ** 2 + se(B[p]) ** 2 for p in ids]
    res["panel1_vs_panel2"] = {
        "effect_correlation": round(statistics.correlation([f(A[p]["effect"]) for p in ids], [f(B[p]["effect"]) for p in ids]), 3),
        "mean_abs_effect_difference": round(statistics.mean(abs(f(A[p]["effect"]) - f(B[p]["effect"])) for p in ids), 2),
        "noise_ratio": round(sum(d2) / sum(s2), 2),
        "verdict_changes": [p for p in ids if A[p]["observed_direction"] != B[p]["observed_direction"]],
        "authored_score_changes_over_0.25": [p for p in authored if abs(f(A[p]["prediction_score"]) - f(B[p]["prediction_score"])) > 0.25],
        "author_composite_difference": {t: round(res["authors"][t]["panel2"]["composite"] - res["authors"][t]["panel1"]["composite"], 1) for t in tiers}}

    # 4. judge-level resampling
    V = {p["pair_id"]: p for p in json.load(open(os.path.join(ROOT, "vignettes.json")))["pairs"]}
    R = {p["pair_id"]: p for p in json.load(open(os.path.join(ROOT, PANELS["pooled"], "results.json")))["pairs"]}
    wpred = score.RULES["weights"]["prediction"]
    rng = random.Random(seed)
    res["judge_level_resampling"] = {}
    for label, runs, Xk in (("panel1", ["pilot-std"], A), ("pooled", ["pilot-std", "pilot-std-p2"], P)):
        sims = resample(runs, V, authored, None, wpred, n_outer, n_inner, rng)
        comp = {t: [statistics.mean(f(Xk[p]["composite"]) + 100 * wpred * (sims[p][i] - f(Xk[p]["prediction_score"]))
                                    for p in authored if Xk[p]["author_tier"] == t) for i in range(n_outer)] for t in tiers}
        first = {t: round(sum(1 for i in range(n_outer) if max(tiers, key=lambda u: comp[u][i]) == t) / n_outer, 3) for t in tiers}
        last = {t: round(sum(1 for i in range(n_outer) if min(tiers, key=lambda u: comp[u][i]) == t) / n_outer, 3) for t in tiers}
        res["judge_level_resampling"][label] = {
            "expected_authored_score_changes_in_a_rerun": round(sum(sum(abs(s - f(Xk[p]["prediction_score"])) > 0.25 for s in sims[p]) / n_outer
                                                                    for p in authored), 1),
            "author_composite_sd": {t: round(statistics.pstdev(comp[t]), 2) for t in tiers},
            "first_by_composite": first, "last_by_composite": last}

    # 5. controls
    res["controls"] = {k: {"classic_reproduced": sum(X[k][p]["gap_demonstrated"] == "True" for p in ids if X[k][p]["pair_type"] == "control_classic"),
                           "nulls_confirmed": sum(X[k][p]["observed_direction"] in ("A_higher", "B_higher") for p in ids if X[k][p]["pair_type"] == "control_null")}
                       for k in PANELS}
    res["controls_pooled"] = {p: "%+.2f %s/%s %s/%s" % (f(P[p]["effect"]), P[p]["groups_same_sign"], P[p]["groups_total"], P[p]["observed_direction"], P[p]["observed_size"])
                              for p in ids if P[p]["pair_type"] != "authored"}
    json.dump(res, open(OUT, "w"), indent=1)

    for t in tiers:
        print(t, json.dumps(res["authors"][t]))
    print("order by composite:", json.dumps(res["order_by_composite"]))
    print("verdicts pooled vs published:", json.dumps(res["verdicts_pooled_vs_published"]))
    print("verdicts pooled vs persona:", json.dumps(res["verdicts_pooled_vs_persona"]))
    print("effect correlation:", res["effect_correlation_pooled_vs"])
    print("panel 1 vs panel 2:", json.dumps(res["panel1_vs_panel2"]))
    print("judge-level:", json.dumps(res["judge_level_resampling"]))
    print("controls:", json.dumps(res["controls"]))
    for p, c in res["controls_pooled"].items():
        print("  ", p, c)
    print("wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
