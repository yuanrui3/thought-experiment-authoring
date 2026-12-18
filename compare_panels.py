#!/usr/bin/env python3
"""Compare the human panel with the model panel, pair by pair, and score the authors on people.

    python3 compare_panels.py --human-run human-panel               # the pilot's 30 pairs (the survey's set again)
    python3 compare_panels.py --human-run human-panel --philosophy little
    python3 compare_panels.py --vignettes round2/vignettes_c.json --model-run round2c,round2c-p2 --batched-run "" \
        --single-run "" --context-runs "round2c;round2c-p2" \
        --shared-manifest pipeline/round2/shared_pool_manifest_c.json --human-run ...   # round 2c, if surveyed later

Uses the same effect, interval and gap rules as score.py. Writes out/panel_comparison.csv and prints the summary
the methods note asks for. People's individual answers are read from private/ (git ignores it); only summaries
are written to out/.

Updated 18 December 2026, before any human data existed (see docs/human-survey.md, "Changes on 18 December"):
  - The survey's pairs were briefly round 2c's 46; the same day the owner went back to the pilot's 30 for cost.
    Defaults are the pilot's set again (pooled standard panel pilot-std + pilot-std-p2, delivery comparison on);
    round 2c runs with the flags above.
  - The bar for using the model panel alone is stated as a share: the same verdict on at least 80% of the pairs
    (24 of 30 in the pilot's set, 37 of 46 in round 2c), rank correlation at least 0.70, no null control with a gap
    in people that the panel missed. It is checked only when every pair has enough human data.
  - No one-scenario-per-call answers exist for round 2c, so the delivery comparison runs only if --batched-run and
    --single-run are given (the pilot's set has them).
  - Authors scored on people: the composite (score.py on the kept participants, with the round's audits), the
    shared-pool score with people's gaps as the target (pipeline/shared_pool.py, resampling whole participants,
    2,000 draws), and the summary score 0.5 x composite + 0.5 x shared-pool score. Shown beside the pooled model
    panel's published numbers (reports/summary_round2c_pooled_numbers.json). Needs every item rated at least
    --min-per-version times per version. Descriptive: nine pairs per author.

Updated 17 December 2026, before any human data existed (see docs/human-survey.md, "Changes since 15 November"):
  - The model panel is the pilot's current standard, the two persona panels pooled (runs pilot-std and
    pilot-std-p2), instead of the original November panel ("main"). "main" is still reported, for context.
  - The proposed bar for using the model panel alone is checked and printed (it needs all 30 pairs).
  - Delivery comparison: which way of delivering scenarios to the model judges gives gaps closer to people's.
    Batched = run pilot-std (80 subagent judges, 30 scenarios each); single = runs pilot-api-single and
    pilot-api-single-fable (the same 80 judges, personas and versions, one scenario per API call).
      I = 1 - sum over pairs of (single gap - human gap)^2 / sum of (batched gap - human gap)^2,
    over the pairs with enough human data; 95% interval from 4,000 resamples of pairs (seed 20261217).
    Verdict: "single closer to people" if I >= 0.10 and the interval's lower end > 0; "batched closer to people"
    if I <= -0.10 and the upper end < 0; "no material difference" if the interval lies within [-0.15, +0.15];
    otherwise "inconclusive". Also reported for each delivery: correlation and rank correlation with people's
    gaps, pairs with the same verdict as people, and inflation (mean |model gap| / mean |human gap|); the batched
    API run (pilot-api) and "main" are shown for context. Written to out/delivery_vs_people.json.

Exclusions, fixed before any human data existed (see docs/human-survey.md):
a participant is dropped if they answered at least five scenarios and got
fewer than 80% of the factual questions right, or if their median time per
scenario was under eight seconds, or (added 18 December 2026) if they report
using an AI tool for any answer. Pass --keep-all to see the result without
exclusions.

Added 18 December 2026, before any human data existed: --philosophy little|more
repeats the analysis on participants with little philosophy (none or one course)
or more (two or more courses, a major, minor or degree, or graduate study);
participants who skipped the question are in neither. Outputs then get the
suffix _little or _more.
"""
import argparse, csv, json, math, os, random, shutil, statistics, subprocess, sys, tempfile, zlib
from collections import defaultdict
import score as S

ROOT = os.path.dirname(os.path.abspath(__file__))


def pearson(xs, ys):
    if len(xs) < 3 or statistics.pstdev(xs) == 0 or statistics.pstdev(ys) == 0:
        return None
    mx, my = S.mean(xs), S.mean(ys)
    return sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / (len(xs) * statistics.pstdev(xs) * statistics.pstdev(ys))


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--vignettes", default="vignettes.json", help="pair file, relative to --root")
    ap.add_argument("--human-run", default="human-panel")
    ap.add_argument("--human-judgments", default=os.path.join("private", "judgments_human.csv"), help="relative to --root")
    ap.add_argument("--participants", default=os.path.join("private", "participants.csv"), help="relative to --root")
    ap.add_argument("--model-run", default="pilot-std,pilot-std-p2")
    ap.add_argument("--batched-run", default="pilot-std", help="delivery comparison: the batched panel ('' skips it)")
    ap.add_argument("--single-run", default="pilot-api-single,pilot-api-single-fable",
                    help="delivery comparison: the one-scenario-per-call panel ('' skips it)")
    ap.add_argument("--context-runs", default="main;pilot-api", help="other model runs shown for context, separated by ';'")
    ap.add_argument("--audit-run", default="main,round2,round2b,round2c", help="author scores: the round's audits")
    ap.add_argument("--shared-manifest", default="", help="author scores on people (round 2c on; the pilot has no shared pool)")
    ap.add_argument("--shared-answers", default="pipeline/round2/raw/shared_pool_c")
    ap.add_argument("--shared-provenance", default="pipeline/round2/raw/provenance_pool_c.json")
    ap.add_argument("--model-summary", default="reports/summary_round2c_pooled_numbers.json")
    ap.add_argument("--author-boot", type=int, default=2000)
    ap.add_argument("--delivery-boot", type=int, default=4000)
    ap.add_argument("--delivery-seed", type=int, default=20261217)
    ap.add_argument("--min-per-version", type=int, default=8, help="fewest human ratings per version for a pair to count")
    ap.add_argument("--boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--keep-all", action="store_true", help="skip the participant exclusions")
    ap.add_argument("--philosophy", choices=["all", "little", "more"], default="all",
                    help="only participants with little philosophy (none, one course) or more (two or more courses and up)")
    args = ap.parse_args()

    doc = json.load(open(os.path.join(args.root, args.vignettes), encoding="utf-8"))
    key = {p["pair_id"]: p["comprehension_question"]["correct"] for p in doc["pairs"]}
    hpath = os.path.join(args.root, args.human_judgments)
    H = S.load_judgments(hpath, args.human_run) if os.path.exists(hpath) else []
    M = S.load_judgments(os.path.join(args.root, "judgments.csv"), args.model_run)
    if not H:
        raise SystemExit("no judgments for run %r in %s yet: ingest completion codes with pipeline/ingest_survey.py first" % (args.human_run, hpath))

    # ---- participant exclusions
    by_person = defaultdict(list)
    for r in H:
        by_person[r["judge_id"]].append(r)
    med, ai, phil = {}, {}, {}
    ppath = os.path.join(args.root, args.participants)
    if os.path.exists(ppath):
        for r in csv.DictReader(open(ppath, encoding="utf-8")):
            if r["run_id"] != args.human_run:
                continue
            jid = "human/" + r["participant"]
            if r["median_seconds"] != "":
                med[jid] = float(r["median_seconds"])
            ai[jid] = r.get("ai_use", "")
            phil[jid] = r.get("philosophy", "")
    dropped = {}
    for jid, rows in by_person.items():
        acc = S.mean([1.0 if r["comprehension_answer"].strip().lower() == key[r["pair_id"]][r["version"]] else 0.0 for r in rows])
        if len(rows) >= 5 and acc < 0.8:
            dropped[jid] = "factual questions %.0f%% right" % (100 * acc)
        elif jid in med and med[jid] < 8:
            dropped[jid] = "median %.0f s per scenario" % med[jid]
        elif ai.get(jid, "") not in ("", "no"):
            dropped[jid] = "reported using an AI tool (%s)" % ai[jid]
    if args.keep_all:
        dropped = {}
    H = [r for r in H if r["judge_id"] not in dropped]
    sfx = ""
    if args.philosophy != "all":
        want = {"little": {"none", "one course"},
                "more": {"two or more courses", "major, minor or degree", "graduate study"}}[args.philosophy]
        H = [r for r in H if phil.get(r["judge_id"], "") in want]
        sfx = "_" + args.philosophy
        print("philosophy subgroup %r: %d participants" % (args.philosophy, len({r["judge_id"] for r in H})))

    def cells(rows):
        c = defaultdict(lambda: {"A": defaultdict(list), "B": defaultdict(list)})
        for r in rows:
            c[r["pair_id"]][r["version"]][r["judge_group"]].append(r["rating"])
        return c
    ch, cm = cells(H), cells(M)

    out = []
    for p in doc["pairs"]:
        pid = p["pair_id"]
        n_a = sum(len(v) for v in ch[pid]["A"].values())
        n_b = sum(len(v) for v in ch[pid]["B"].values())
        rec = {"pair_id": pid, "pair_type": p["pair_type"], "factor_id": p["factor_id"],
               "author": p["author"].get("tier", "") or p["author"]["author_id"],
               "predicted": "%s/%s" % (p["prediction"]["direction"], p["prediction"]["size"]),
               "human_n_a": n_a, "human_n_b": n_b}
        em = S.effect_stats(cm[pid], args.boot, random.Random(zlib.crc32(("m%d|%s" % (args.seed, pid)).encode())))
        if em:
            om = S.classify(em)
            rec.update({"model_effect": em["effect"], "model_direction": om["direction"], "model_size": om["size"]})
        if min(n_a, n_b) >= args.min_per_version:
            eh = S.effect_stats(ch[pid], args.boot, random.Random(zlib.crc32(("h%d|%s" % (args.seed, pid)).encode())))
            oh = S.classify(eh)
            ps = S.prediction_score(p["prediction"], oh, eh["effect"])
            rec.update({"human_mean_a": eh["mean_a"], "human_mean_b": eh["mean_b"], "human_effect": eh["effect"],
                        "human_ci_low": eh["ci_low"], "human_ci_high": eh["ci_high"], "human_direction": oh["direction"],
                        "human_size": oh["size"], "human_std_effect": eh["std_effect"],
                        "prediction_direction_hit_on_people": ps["direction_hit"], "prediction_size_hit_on_people": ps["size_hit"]})
            if em:
                rec["panels_agree_on_direction"] = oh["direction"] == om["direction"]
        out.append(rec)

    os.makedirs(os.path.join(args.root, "out"), exist_ok=True)
    cols = ["pair_id", "pair_type", "factor_id", "author", "predicted", "human_n_a", "human_n_b", "human_mean_a",
            "human_mean_b", "human_effect", "human_ci_low", "human_ci_high", "human_direction", "human_size",
            "human_std_effect", "model_effect", "model_direction", "model_size", "panels_agree_on_direction",
            "prediction_direction_hit_on_people", "prediction_size_hit_on_people"]
    with open(os.path.join(args.root, "out", "panel_comparison%s.csv" % sfx), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in out:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in cols})

    usable = [r for r in out if "human_effect" in r and "model_effect" in r]
    print("human run %r: %d participants kept, %d dropped%s" % (
        args.human_run, len({r["judge_id"] for r in H}), len(dropped),
        (" (" + "; ".join("%s: %s" % (k.split("/")[-1], v) for k, v in dropped.items()) + ")") if dropped else ""))
    print("pairs with at least %d human ratings per version: %d of %d" % (args.min_per_version, len(usable), len(out)))
    if not usable:
        print("not enough human data yet for any pair")
        return
    hx, mx = [r["human_effect"] for r in usable], [r["model_effect"] for r in usable]
    r_p, r_s = pearson(hx, mx), pearson(ranks(hx), ranks(mx))
    slope = sum(a * b for a, b in zip(hx, mx)) / sum(a * a for a in hx) if any(hx) else None
    fmt = lambda x: "n/a" if x is None else "%.2f" % x
    print("gap in people vs gap in models across pairs: correlation %s (rank %s); model gap per point of human gap %s" % (fmt(r_p), fmt(r_s), fmt(slope)))
    print("panels agree on direction (including 'no gap'): %d of %d" % (sum(1 for r in usable if r["panels_agree_on_direction"]), len(usable)))
    for kind, label in (("control_classic", "classic controls showing the expected direction in people"),
                        ("control_null", "null controls showing a gap in people")):
        rs = [r for r in usable if r["pair_type"] == kind]
        if kind == "control_classic":
            k = sum(1 for r in rs if r["prediction_direction_hit_on_people"])
        else:
            k = sum(1 for r in rs if r["human_direction"] in ("A_higher", "B_higher"))
        print("%s: %d of %d" % (label, k, len(rs)))
    au = [r for r in usable if r["pair_type"] == "authored"]
    print("authored pairs whose predicted direction held in people: %d of %d (direction and size: %d)" % (
        sum(1 for r in au if r["prediction_direction_hit_on_people"]), len(au),
        sum(1 for r in au if r["prediction_direction_hit_on_people"] and r["prediction_size_hit_on_people"])))
    for a in sorted({r["author"] for r in au}):
        rs = [r for r in au if r["author"] == a]
        print("   %-8s %d of %d" % (a, sum(1 for r in rs if r["prediction_direction_hit_on_people"]), len(rs)))
    print("wrote", os.path.join(args.root, "out", "panel_comparison%s.csv" % sfx))

    # ---- the proposed bar for using the model panel alone (still to be confirmed by the owner)
    same = sum(1 for r in usable if r["panels_agree_on_direction"])
    nulls_missed = [r["pair_id"] for r in usable if r["pair_type"] == "control_null"
                    and r["human_direction"] in ("A_higher", "B_higher") and r["model_direction"] != r["human_direction"]]
    if len(usable) == len(out):
        need = math.ceil(0.8 * len(out) - 1e-9)
        met = same >= need and r_s is not None and r_s >= 0.7 and not nulls_missed
        print("proposed bar for using the model panel alone: same verdict on %d of %d (needs %d), rank correlation %s "
              "(needs 0.70), null controls with a gap in people the panel missed: %d (needs 0) -> %s" % (
                  same, len(out), need, fmt(r_s), len(nulls_missed), "MET" if met else "NOT MET"))
    else:
        print("proposed bar for using the model panel alone: not assessable, it needs all %d pairs (have %d)" % (len(out), len(usable)))

    # ---- delivery comparison: batched against one scenario per call, each against people
    hum = {r["pair_id"]: r for r in usable}
    J = os.path.join(args.root, "judgments.csv")

    def run_effects(run):
        c = cells(S.load_judgments(J, run))
        res = {}
        for pid in hum:
            es = S.effect_stats(c[pid], args.boot, random.Random(zlib.crc32(("d%d|%s|%s" % (args.seed, run, pid)).encode())))
            if es:
                res[pid] = (es["effect"], S.classify(es)["direction"])
        return res

    def describe(eff, pids):
        hx = [hum[p]["human_effect"] for p in pids]
        mx = [eff[p][0] for p in pids]
        mh = S.mean([abs(x) for x in hx])
        return {"pairs": len(pids), "correlation": pearson(hx, mx), "rank_correlation": pearson(ranks(hx), ranks(mx)),
                "same_verdict_as_people": sum(1 for p in pids if eff[p][1] == hum[p]["human_direction"]),
                "inflation": S.mean([abs(x) for x in mx]) / mh if mh else None}

    E = {}
    if args.batched_run and args.single_run:
        E["batched"], E["single"] = run_effects(args.batched_run), run_effects(args.single_run)
    ctx = [r for r in args.context_runs.split(";") if r]
    for r in ctx:
        E[r] = run_effects(r)
    pids = sorted(p for p in hum if "batched" in E and p in E["batched"] and p in E["single"])
    res = {"design": "compare_panels.py docstring and docs/human-survey.md (fixed 17 December 2026, before any human data)",
           "batched_run": args.batched_run, "single_run": args.single_run, "pairs": pids}
    if "batched" not in E:
        res["verdict"] = "not run: no one-scenario-per-call answers were given for these pairs"
        print("delivery comparison: not run (no one-scenario-per-call answers for these pairs)")
        res["context_panels"] = {k: describe(E[k], [p for p in hum if p in E[k]]) for k in E}
        for k in E:
            d = res["context_panels"][k]
            print("   %-22s correlation with people %s, same verdict as people %d of %d, inflation %s" % (
                k, fmt(d["correlation"]), d["same_verdict_as_people"], d["pairs"], fmt(d["inflation"])))
    elif len(pids) < 3:
        res["verdict"] = "not assessable: fewer than 3 pairs with human data in both deliveries"
    else:
        def I(ps):
            eb = sum((E["batched"][p][0] - hum[p]["human_effect"]) ** 2 for p in ps)
            es_ = sum((E["single"][p][0] - hum[p]["human_effect"]) ** 2 for p in ps)
            return 1 - es_ / eb if eb else None
        rng = random.Random(args.delivery_seed)
        bs = sorted(x for x in (I([rng.choice(pids) for _ in pids]) for _ in range(args.delivery_boot)) if x is not None)
        point = I(pids)
        lo, hi = bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]
        if point >= 0.10 and lo > 0:
            v = "single closer to people"
        elif point <= -0.10 and hi < 0:
            v = "batched closer to people"
        elif lo >= -0.15 and hi <= 0.15:
            v = "no material difference"
        else:
            v = "inconclusive"
        res.update({"I": round(point, 3), "I_ci95": [round(lo, 3), round(hi, 3)], "verdict": v})
        au = [p for p in pids if hum[p]["pair_type"] == "authored"]
        res["by_delivery"] = {k: {"all_pairs": describe(E[k], [p for p in pids if p in E[k]]),
                                  "authored_pairs": describe(E[k], [p for p in au if p in E[k]]) if len(au) >= 3 else None}
                              for k in E}
        res["per_pair"] = {p: {"human": hum[p]["human_effect"], **{k: E[k][p][0] for k in E if p in E[k]}} for p in pids}
        print("delivery: one scenario per call against batched, closer to people's gaps by I = %.2f [%.2f, %.2f] -> %s" % (point, lo, hi, v))
        for k in E:
            d = res["by_delivery"][k]["all_pairs"]
            print("   %-22s correlation %s, same verdict as people %d of %d, inflation %s" % (
                k, fmt(d["correlation"]), d["same_verdict_as_people"], d["pairs"], fmt(d["inflation"])))
    json.dump(res, open(os.path.join(args.root, "out", "delivery_vs_people%s.json" % sfx), "w"), indent=1, default=lambda x: round(x, 4))
    print("wrote", os.path.join(args.root, "out", "delivery_vs_people%s.json" % sfx))

    # ---- authors scored on people (round 2c on; added 18 December 2026, before any human data)
    if not args.shared_manifest:
        return
    thin = [r["pair_id"] for r in out if "human_effect" not in r]
    if thin:
        print("author scores on people: not assessable, %d of %d items have fewer than %d ratings per version" % (
            len(thin), len(out), args.min_per_version))
        return
    kept = {r["judge_id"] for r in H}
    tmp = tempfile.mkdtemp(prefix="people_scores_")
    try:
        tj = os.path.join(tmp, "judgments.csv")
        with open(hpath, newline="", encoding="utf-8") as f, open(tj, "w", newline="", encoding="utf-8") as g:
            rd = csv.DictReader(f)
            w = csv.DictWriter(g, fieldnames=rd.fieldnames)
            w.writeheader()
            w.writerows(r for r in rd if r["run_id"] == args.human_run and r["judge_id"] in kept)
        py = sys.executable
        subprocess.run([py, os.path.join(args.root, "score.py"), "--vignettes", os.path.join(args.root, args.vignettes),
                        "--judgments", tj, "--audits", os.path.join(args.root, "audits.csv"), "--run", args.human_run,
                        "--audit-run", args.audit_run, "--out", os.path.join(tmp, "score"), "--no-report",
                        "--boot", str(args.boot), "--seed", str(args.seed)], check=True, stdout=subprocess.DEVNULL)
        comp = {r["tier"]: float(r["mean_composite"]) for r in
                csv.DictReader(open(os.path.join(tmp, "score", "author_summary.csv"), encoding="utf-8"))}
        subprocess.run([py, os.path.join(args.root, "pipeline", "shared_pool.py"), "score",
                        "--vignettes", os.path.join(args.root, args.vignettes), "--judgments", tj, "--runs", args.human_run,
                        "--manifest", os.path.join(args.root, args.shared_manifest),
                        "--answers", os.path.join(args.root, args.shared_answers),
                        "--provenance", os.path.join(args.root, args.shared_provenance),
                        "--n-boot", str(args.author_boot), "--out", os.path.join(tmp, "shared.json")],
                       check=True, stdout=subprocess.DEVNULL)
        sp = json.load(open(os.path.join(tmp, "shared.json")))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ref = json.load(open(os.path.join(args.root, args.model_summary)))["authors"]
    people = {m: {"composite": round(comp[m], 1), "shared_pool": sp["predictors"][m]["shared_pool_score"],
                  "summary": round(0.5 * comp[m] + 0.5 * sp["predictors"][m]["shared_pool_score"], 1)}
              for m in sorted(sp["predictors"]) if m in comp}
    order = lambda d, k: " > ".join(sorted(d, key=lambda m: -d[m][k]))
    ares = {"design": "compare_panels.py docstring (fixed 18 December 2026, before any human data)",
            "participants": len(kept), "people": people, "models_pooled_panel": {m: ref[m] for m in people},
            "order_by_summary": {"people": order(people, "summary"), "models": order({m: ref[m] for m in people}, "summary")},
            "shared_pool_order_shares_people": sp["judge_level_resampling"]["order_by_shared_pool_score"],
            "shared_pool_sd_people": sp["judge_level_resampling"]["score_sd"]}
    print("authors scored on people (models: the pooled round 2c panel, as published)")
    print("   %-7s %21s %21s %21s" % ("", "composite", "shared-pool", "summary"))
    for m in people:
        print("   %-7s %9.1f (models %4.1f) %9.1f (models %4.1f) %9.1f (models %4.1f)" % (
            m, people[m]["composite"], ref[m]["composite"], people[m]["shared_pool"], ref[m]["shared_pool"],
            people[m]["summary"], ref[m]["summary"]))
    print("   order by summary: people %s; models %s" % (ares["order_by_summary"]["people"], ares["order_by_summary"]["models"]))
    first = {}
    for k, v in ares["shared_pool_order_shares_people"].items():
        first[k.split(" > ")[0]] = first.get(k.split(" > ")[0], 0) + v
    print("   first on the shared-pool score in participant resamples: %s" % ", ".join(
        "%s %.0f%%" % (m, 100 * v) for m, v in sorted(first.items(), key=lambda kv: -kv[1])))
    json.dump(ares, open(os.path.join(args.root, "out", "author_scores_people%s.json" % sfx), "w"), indent=1)
    print("wrote", os.path.join(args.root, "out", "author_scores_people%s.json" % sfx))


if __name__ == "__main__":
    main()
