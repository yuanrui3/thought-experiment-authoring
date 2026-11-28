# Fixing the rerun estimate

*28 November 2026, at the owner's request ("go ahead with fixing the rerun estimate"). The candidates, the validation and the pass mark were committed before any number was computed (commit 21b4742, `pipeline/rerun_estimate.py`). Numbers are in `reports/rerun_estimate_numbers.json`, rebuilt by `python3 pipeline/rerun_estimate.py validate` (about 40 minutes on 4 cores).*

## Bottom line

Every panel analysis since round 2b has reported **"expected authored score changes in a rerun"**: how many authored pairs would see their prediction score move by more than 0.25 if the same panel design were run again. That figure came from resampling whole judges and comparing each resample with the observed panel (estimator **E0**). A resample sits one draw of noise from the observed panel, but a real rerun sits two draws away. So E0 was suspected of undercounting.

**It does. In a simulation where the true rerun count is known, E0 undercounts by a factor of 1.7.** E2, an estimator corrected by resampling twice, is adopted from now on: it is the only one that passed all three criteria set in advance.

| Estimator | True count ÷ estimate, three rounds pooled (needed 0.80–1.25) | Each round: 2b / 2c / pilot (needed 0.67–1.50) | Real reruns: predicted total, 90% range (6 seen) | Passes |
|---|---|---|---|---|
| E0, the old one: resample against the observed panel | **1.71** ✗ | 1.63 / 1.59 / 2.24 ✗ | 4.0 [1, 7] ✓ | no |
| E1: two resamples against each other | **1.05** ✓ | 0.97 / 0.98 / **1.51** ✗ | 6.9 [3, 11] ✓ | no |
| E2: E1, scaled by its own shortfall in a second round of resampling | **0.90** ✓ | 0.86 / 0.81 / 1.25 ✓ | 7.8 [4, 12] ✓ | **yes: adopted** |

A ratio above 1 means the estimator undercounts; below 1, it overcounts.

To be blunt about the choice: **E1 is better calibrated overall.** It is within 3% of the truth on rounds 2b and 2c, and it misses only the pilot's band, by 0.013, which is within the simulation's noise. E2 overcounts by 15–20% on rounds 2b and 2c and still undercounts the pilot by a fifth. The rule fixed in advance picks the estimator that passes, and that is E2. I'm following the rule. E2's errors at least lean toward caution on two of the three rounds.

## The corrected numbers

| Round | Panel | Old estimate (E0, as committed) | **New estimate (E2)** | Real rerun |
|---|---|---|---|---|
| Round 2b (27 authored pairs, 5 ratings per model and version per panel) | panel 1 | 1.6 | **3.7** | 1 changed |
| | panel 2 | – | **3.6** | |
| | both pooled | 0.7 | **1.2** | |
| Round 2c (36 pairs, 10 per panel) | panel 1 | 1.0 | **2.4** | 3 changed |
| | panel 2 | – | **3.2** | |
| | both pooled | 0.7 | **1.2** | |
| Pilot (20 pairs, 10 per panel) | panel 1 | 1.1 | **1.9** | 2 changed |
| | panel 2 | – | **0.8** | |
| | both pooled | 0.6 | **1.3** | |

What this changes:

1. **Even the two-panel standard is expected to change about one authored score in a full rerun.** That is 1.2 to 1.3 per round, where E0 said 0.6 to 0.7. In the pilot each authored pair is worth up to 8 composite points. So a complete rerun of the pilot's two panels would, roughly 70% of the time (a Poisson approximation), move at least one author by about 8 points. Pooling still halves the changes, just from a higher starting point.
2. **Round 2c's "more ratings" test would now pass, narrowly.** Its criterion C1 needed the pooled panels to have at most half the expected changes of one panel. Under E0 that failed (0.7 against 1.0), and the owner adopted two panels per round anyway (METHODS item 21). Under E2 it passes: 1.18 against a limit of 1.22 (half of panel 1's 2.44), or 1.41 using the mean of both panels. This check is post hoc, but the override and the test now point the same way.
3. **The earlier comparisons of agreement rules stand.** The agreement-rule change, the ceiling-abstention test and the judge-weighting test all compared rules using E0 on both sides. Their absolute stability numbers are too low by roughly the same factor, but each comparison is like for like, so none of those decisions changes. Those reports now carry a note to that effect.
4. **First- and last-place shares are unchanged and out of scope.** They are bootstrap support for the observed panel, not rerun probabilities. The same mechanism suggests that shares near a tie are optimistic, such as Fable first in 89% of the pilot's pooled resamples. *(Update: tested afterwards in `reports/First- and last-place shares.md`. No corrected estimator beat the current shares; they stay, read as resampling support.)*

## How the test worked

Three estimators all use the same judge-level resampling as before: one judge unit is the x and y judge of one model, units are resampled within each model, and the scoring uses the current rules with 400 interval resamples.

- **E0 (old):** the mean, over resamples, of the number of pairs whose score differs from the observed panel's by more than 0.25.
- **E1:** the same count between pairs of independent resamples. This is the bootstrap analogue of a rerun: two panels drawn from the same population.
- **E2:** E1 multiplied by E1(observed) ÷ mean E1(resamples of the observed panel). In the bootstrap world the observed panel plays the truth, so this ratio measures how far E1 falls short and scales E1 up by it (an iterated bootstrap).

**V1, the known-truth simulation, was the main test.**
- For each round, the population was that round's two real panels pooled. A "panel" drew the real panel size of judge units per model, with replacement.
- The truth was the mean number of score changes between 80 independent panel draws.
- Each estimator was applied to 24 of those draws as the observed panel, and its mean was compared with the truth.

| Round | Judge units per model | True changes between two panels | Mean E0 | Mean E1 | Mean E2 |
|---|---|---|---|---|---|
| Round 2b | 5 | 3.11 | 1.91 | 3.20 | 3.64 |
| Round 2c | 10 | 2.38 | 1.50 | 2.44 | 2.94 |
| Pilot | 10 | 1.46 | 0.65 | 0.97 | 1.16 |

**V2 checked the estimators against the three real reruns.** Each estimator was applied to each real panel alone. That gave per-pair change probabilities, which were averaged over a round's two panels. The 6 real changes were then compared with the 90% range of the predicted total. All three estimators pass, so V2 has little power, as expected: E0's range of 1 to 7 also contains 6. It is a sanity check that none of them is wildly off.

## Caveats

- **The simulation assumes the bootstrap world mimics the real one.** In that world the population is the two real panels pooled. That is the standard logic of an iterated bootstrap, not a proof. The real reruns agree in direction: 6 changes were seen, E0 predicted 4.0 and E2 predicted 7.8. But six events can't separate the estimators.
- **The pilot is the hard case.** Even E2 undercounts it by about a fifth, and E1 by a third. Several of its 20 pairs have gaps within 0.2 of the bar, and that is where the plug-in bias is largest.
- **The pooled estimates are not validated at their own size.** The simulation's population is just the two panels, so it can't hold a pooled-size panel. The pooled numbers apply the same method to 20 ratings per model and version.
- **E2 is noisy panel by panel.** Its correction ratio ranged from 0.83 to 1.27 across the panels here. It also costs more: about 1,500 rescorings per panel, a few minutes on 4 cores.

## From now on

- Every new panel analysis reports `python3 pipeline/rerun_estimate.py estimate --vignettes FILE --runs RUN[,RUN2] --method E2`, which is now the default method, for each panel and for the pooled panels.
- The committed analysis scripts and their numbers files for rounds 2b and 2c and the pilot stay as they are, as records. Their reports carry update notes with the E2 numbers above.
- Correction made alongside this test: the pilot report and METHODS item 22 first cited only two of the three real reruns ("2.1 expected, 5 seen, about a 6% chance"). Counting round 2b, 3.7 were expected and 6 seen, which on its own proves little. The simulation is what shows the bias.
