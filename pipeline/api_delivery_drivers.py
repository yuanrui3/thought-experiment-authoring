#!/usr/bin/env python3
"""Exploratory, NOT pre-registered: which items drive the Q2 batching effect of the API delivery check.

    python3 pipeline/api_delivery_drivers.py     # writes reports/api_delivery_drivers_numbers.json

Added 12 December 2026, after the pre-registered analysis (pipeline/api_delivery.py analyse) had run, at the owner's
request. It changes no verdict, score or number of the pre-registered analysis.

For each model in run pilot-api-single (C), it recomputes the model's own item gaps under C and B (pilot-api) and
under the two subagent panels A1 and A2, with pipeline/api_delivery.py's model_gaps (standard errors from resampling
that model's 20 judges). Each item's share of NR(C, B) is (C gap - B gap)^2 / sum over items of (se_C^2 + se_B^2), so
the shares add up to NR(C, B). Resampling uses its own random stream (seed 20261211, models in the order haiku,
sonnet, opus), so NR(C, B) here differs slightly from the pre-registered analysis, whose stream is shared with Q1.
"""
import json, os, random, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import api_delivery as ad  # noqa: E402

OUT = os.path.join(ROOT, "reports", "api_delivery_drivers_numbers.json")


def main():
    V = {p["pair_id"]: p for p in json.load(open(os.path.join(ROOT, "vignettes.json")))["pairs"]}
    rng = random.Random(ad.SEED)
    res = {"note": "exploratory, not pre-registered; see the docstring of pipeline/api_delivery_drivers.py", "models": {}}
    for m in ("haiku", "sonnet", "opus"):
        mid = ad.MODEL_ID[m]
        C = ad.model_gaps([ad.RUN_C], mid, V, rng)
        B = ad.model_gaps([ad.RUN_B], mid, V, rng)
        A1 = ad.model_gaps([ad.A1], mid, V, rng)
        A2 = ad.model_gaps([ad.A2], mid, V, rng)
        ids = sorted(set(C) & set(B))
        s2 = sum(C[p]["se"] ** 2 + B[p]["se"] ** 2 for p in ids)
        items = []
        for p in ids:
            c, b, a1, a2 = C[p]["effect"], B[p]["effect"], A1[p]["effect"], A2[p]["effect"]
            items.append({"pair_id": p, "factor": V[p]["factor_id"] if V[p]["pair_type"] != "control_null" else "null",
                          "type": V[p]["pair_type"], "B": round(b, 2), "C": round(c, 2), "A1": round(a1, 2), "A2": round(a2, 2),
                          "C_minus_B": round(c - b, 2), "share_of_NR": round((c - b) ** 2 / s2, 3),
                          "C_outside_B_A1_A2": c > max(b, a1, a2) or c < min(b, a1, a2)})
        items.sort(key=lambda x: -x["share_of_NR"])
        nr_cb = sum((C[p]["effect"] - B[p]["effect"]) ** 2 for p in ids) / s2
        top3 = sum(x["share_of_NR"] for x in items[:3])
        factors = {}
        for x in items:
            factors.setdefault(x["factor"], []).append(x)
        res["models"][m] = {
            "NR_C_vs_B": round(nr_cb, 2), "NR_A1_vs_A2": round(ad.nr(A1, A2), 2),
            "top3_share_of_NR": round(top3 / nr_cb, 3),
            "items_C_outside_and_share_over_0.1": sum(x["C_outside_B_A1_A2"] and x["share_of_NR"] > 0.1 for x in items),
            "by_factor": {f: {"n": len(v), "mean_C_minus_B": round(statistics.mean(x["C_minus_B"] for x in v), 2),
                              "share_of_NR": round(sum(x["share_of_NR"] for x in v), 2)} for f, v in sorted(factors.items())},
            "items": items}
    json.dump(res, open(OUT, "w"), indent=1)
    for m, r in res["models"].items():
        print("%s: NR(C,B) %.2f (ref %.2f); top 3 items %.0f%% of it" % (m, r["NR_C_vs_B"], r["NR_A1_vs_A2"], 100 * r["top3_share_of_NR"]))
        for x in r["items"][:5]:
            print("   %-28s B %+5.2f  C %+5.2f  A1 %+5.2f  A2 %+5.2f  share %.2f%s" % (
                x["pair_id"], x["B"], x["C"], x["A1"], x["A2"], x["share_of_NR"], "  outside" if x["C_outside_B_A1_A2"] else ""))
        print("   by factor:", {f: (v["mean_C_minus_B"], v["share_of_NR"]) for f, v in r["by_factor"].items()})
    print("wrote", OUT)


if __name__ == "__main__":
    main()
