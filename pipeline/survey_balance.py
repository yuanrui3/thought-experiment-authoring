#!/usr/bin/env python3
"""Coverage check for the survey's form assignment: random forms against a fixed two completes per form.

    python3 pipeline/survey_balance.py            # writes reports/survey_balance_numbers.json

Added 19 December 2026, before any human data, after an outside review pointed out that random assignment of the 20
forms often leaves a pair below the analysis cutoff (compare_panels.py: 8 retained ratings per version) at small
samples. This is a COVERAGE diagnostic only: the share of simulated panels in which at least one pair has fewer than
8 retained ratings on one of its versions. It says nothing about statistical power, and the exclusion and dropout
rates below are assumptions, not estimates.

Designs
  random  each participant gets one of the 20 forms uniformly at random (the page's behaviour without #fNN).
  fixed   exactly 2 completes per form (40 in all). The forms come in exact complements, so every version of every
          pair starts at 20 ratings; any 12 whole-response exclusions leave at least 8, and 13 can leave 7.
Exclusions are whole participants (the plan's exclusions are per participant). A completed response has every item:
the page does not let anyone finish without answering all scenarios, and early stoppers return the study, so their
place is refilled and their partial answers only add ratings.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CUT, SIMS, SEED = 8, 60000, 20261219

man = json.load(open(os.path.join(HERE, "survey_manifest.json")))
forms = sorted(man["forms"])
pairs = sorted({v["pair_id"] for v in man["items"].values()})
V = np.zeros((len(forms), len(pairs)), dtype=int)          # 1 = the form shows version A of the pair
for i, f in enumerate(forms):
    for code in man["forms"][f]:
        k = man["items"][code]
        if k["version"] == "A":
            V[i, pairs.index(k["pair_id"])] = 1
assert (V.sum(0) == len(forms) // 2).all(), "each pair should be A on exactly half the forms"
comp = {f: [g for j, g in enumerate(forms) if (V[j] + V[i] == 1).all()] for i, f in enumerate(forms)}
assert all(len(c) == 1 for c in comp.values()), "every form should have exactly one complement"
rng = np.random.default_rng(SEED)


def miss(counts):                                           # counts: sims x forms (retained completes per form)
    a, b = counts @ V, counts @ (1 - V)
    return float((np.minimum(a, b).min(1) < CUT).mean())


def keep(counts, q, form_q=None):                           # whole-participant exclusions, independently per person
    qs = np.full(len(forms), q) if form_q is None else np.array(form_q)
    return rng.binomial(counts, 1 - qs)


res = {"design": "pipeline/survey_balance.py docstring", "cutoff_per_version": CUT, "sims": SIMS, "seed": SEED,
       "forms": len(forms), "pairs": len(pairs), "complements": {f: comp[f][0] for f in forms}, "miss_share": {}}
M = res["miss_share"]
for n in (24, 32, 40, 48):
    M["random, %d retained" % n] = miss(rng.multinomial(n, [1 / len(forms)] * len(forms), SIMS))
fixed = np.full((SIMS, len(forms)), 2)
rand40 = rng.multinomial(40, [1 / len(forms)] * len(forms), SIMS)
for q in (0.1, 0.2, 0.3):
    M["random, 40 completes, %d%% excluded" % (100 * q)] = miss(keep(rand40, q))
    M["fixed 2 per form, %d%% excluded" % (100 * q)] = miss(keep(fixed, q))
one = [1.0] + [0.1] * (len(forms) - 1)                        # dropout concentrated on one form (f01): all of it lost
M["random, 40 completes, every f01 participant lost + 10% of the rest"] = miss(keep(rand40, None, one))
M["fixed 2 per form, both f01 participants lost + 10% of the rest"] = miss(keep(fixed, None, one))
for k in (12, 13, 16, 20):                                   # exactly k of the 40 fixed completes excluded at random
    idx = np.argsort(rng.random((SIMS, 40)), 1)[:, :k] // 2   # person j sits on form j // 2
    lost = np.zeros((SIMS, len(forms)), dtype=int)
    np.add.at(lost, (np.repeat(np.arange(SIMS), k), idx.ravel()), 1)
    M["fixed 2 per form, exactly %d of 40 excluded at random" % k] = miss(fixed - lost)
# worst case for the fixed design: exclusions aimed at one version of one pair
worst = min(int(min((2 * V).sum(0).min(), (2 * (1 - V)).sum(0).min())) - CUT, 40)
res["fixed_worst_case_safe_exclusions"] = worst
os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
json.dump(res, open(os.path.join(ROOT, "reports", "survey_balance_numbers.json"), "w"), indent=1)
for k, v in M.items():
    print("%-72s %6.2f%%" % (k, 100 * v))
print("fixed design: any %d whole-response exclusions keep every version at >= %d" % (worst, CUT))
