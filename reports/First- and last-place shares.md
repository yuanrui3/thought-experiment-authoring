# First- and last-place shares: tested, and kept

*28 November 2026, at the owner's request ("go ahead with fixing the first-place shares too", then "go ahead with the summary-score shares too"). Two tests, each committed before any of its numbers were computed:*
- *Composite ranks in rounds 2b, 2c and the pilot: commit 03bcc4c, `pipeline/rank_estimate.py`, numbers in `reports/rank_estimate_numbers.json`.*
- *Round 2c's summary-score ranks: commit f5a0dc5, `pipeline/summary_rank_estimate.py`, numbers in `reports/summary_rank_estimate_numbers.json`.*

## Bottom line

The reports quote first- and last-place shares such as "Fable is first in 89% of resamples" and "Opus is first in 96% of draws". These are shares of resamples centred on the observed panel, not the chance that the order holds up. I tested whether a corrected estimator would answer the question readers actually ask: **if the round were run again, how likely is it that the same author comes first (or last)?** Each test compared three candidates against a simulation where that chance is known:

- the current share;
- paired resamples, the analogue of the rerun-count fix (E1);
- an iterated-bootstrap calibration, the analogue of E2, which was adopted for score changes earlier today.

**No new estimator passed, so nothing is adopted.** The fixes that worked for counting score changes don't work for ranks. In every test, the current share had the smallest case-by-case error:

| What is ranked | Rerun meant | Current share | Paired | Calibrated | Adopted |
|---|---|---|---|---|---|
| Composite, rounds 2b, 2c and the pilot | new judges, same pairs | fails one criterion (pilot ratio 1.58, limit 1.50); best error | fails (larger error) | fails (larger error; round 2b ratio 0.62) | none: the current share stays, relabelled |
| Summary score, round 2c | new judges, same pairs | fails one criterion (too cautious, by 0.005 beyond the allowance); best error | fails | fails | none: the current share stays, relabelled |
| Summary score, round 2c | **new pairs and new judges** | **passes** (ratio 1.11; best error) | fails (0.79) | fails (0.67) | **the current share, now validated for this meaning** |

What this means for the claims on record:

1. **"Opus is first in 96% of draws" (round 2c, summary score) stands, with a tested meaning.** It is the chance that a replication with new pairs from each author, judged by a new panel, puts Opus first. In the simulation, this kind of share ran slightly high: 0.85 on average, against a true 0.82. The pooled panel's figures are Opus first 96% and Haiku last 96%. With the same pairs judged again, Opus is first in all draws and Haiku last in 99%.
2. **The composite shares are resampling support, not rerun probabilities.** Over all cases they are close (on average 3 points too high), but the error is a winner's curse. When the panel's leader is the true leader, the share is about right. When a panel happens to put an outsider first, the share still gives it about 45%, while a rerun would agree only 11% of the time. The corrected estimators fix those cases and undercount all the others, which is why they lose.
3. **The pilot's "Fable first in 89%" is mildly optimistic, not badly.** In the simulation (single-panel size), when Fable led, a rerun agreed 81% of the time and the share said 86%. Across all of the pilot's simulated panels, the share for the leader averaged 79% against a true 67%, because Opus or Sonnet sometimes led by chance. The pooled figure (89–90%) can't be checked at its own size.
4. **Round 2c's last place on the composite is close to a coin flip.** In the simulation the observed last-placed author was last again in 55% of reruns. The real rerun agreed: panel 1 put Haiku last and panel 2 put Sonnet last. On the summary score, Haiku is last in 99% of same-pair draws.

## The composite test

The ranking statistic is each author's mean composite. Under judge resampling only the prediction component moves, as in every committed analysis. This statistic is used in all three rounds; mean prediction scores tie too often.

| Round | Place | Rerun agrees (truth, mean over 40 simulated panels) | Current share | Paired | Calibrated |
|---|---|---|---|---|---|
| Round 2b | first | 0.86 | 0.85 | 0.82 | 0.77 |
| | last | 0.90 | 0.89 | 0.84 | 0.85 |
| Round 2c | first | 1.00 | 1.00 | 1.00 | 1.00 |
| | last | 0.55 | 0.64 | 0.57 | 0.49 |
| Pilot | first | 0.67 | 0.79 | 0.72 | 0.67 |
| | last | 1.00 | 1.00 | 1.00 | 1.00 |

| Criterion (set in advance) | Current share | Paired | Calibrated |
|---|---|---|---|
| C1: true ÷ estimated disagreement, pooled (0.80–1.25) | 1.24 ✓ | 0.96 ✓ | 0.83 ✓ |
| C2: each round, 2b / 2c / pilot (0.67–1.50) | 0.93 / 1.27 / **1.58** ✗ | 0.68 / 1.04 / 1.18 ✓ | **0.62** / 0.88 / 1.01 ✗ |
| C3: case-by-case error (RMSE), no worse than the current share | **0.165** ✓ | 0.190 ✗ | 0.209 ✗ |
| C4: real reruns (5 of 6 agreed) inside the 90% range | 4–6 ✓ | 4–6 ✓ | 4–6 ✓ |

Where the error sits (descriptive, added after the results). The 240 simulated cases are grouped by how often a rerun really agrees with the panel's leader (or last place):

| Rerun really agrees | Cases | Truth | Current share | Calibrated |
|---|---|---|---|---|
| under 60% (the panel crowned an outsider) | 24 | 0.11 | 0.45 | 0.20 |
| 60–80% | 29 | 0.70 | 0.74 | 0.61 |
| 80–95% | 107 | 0.90 | 0.89 | 0.83 |
| 95% or more | 80 | 1.00 | 1.00 | 1.00 |

The calibrated estimator is better for the outsider cases but worse for the far more common cases where the panel got it right. The current share is wrong mainly when the panel is wrong, and nothing in one panel tells you which case you're in.

## The summary-score test

Round 2c is the only round with a summary score. The simulation drew judges from round 2c's two panels pooled and pairs from its observed cells: 3 per author and factor, plus the controls by type.

| Target | Place | Truth | Current share | Paired | Calibrated |
|---|---|---|---|---|---|
| Same pairs, new judges | first | 0.95 | 0.95 | 0.92 | 0.91 |
| | last | 0.99 | 0.94 | 0.91 | 0.93 |
| New pairs, new judges | first | 0.82 | 0.85 | 0.78 | 0.74 |
| | last | 0.82 | 0.83 | 0.76 | 0.72 |

- **Same pairs:** true disagreement is tiny (0.031), and the current share puts it at 0.056. That is cautious, and 0.025 apart fails the 0.02 allowance by 0.005. The other two are further off. Round 2c's real rerun agreed on both places (Opus first and Haiku last in both panels), as all three predicted.
- **New pairs:** the current share passes (1.11, and the lowest error at 0.213). The paired (0.79) and calibrated (0.67) versions are too cautious. No real check is possible, because no author has written a second set of round-2c pairs.

## Caveats

- **The simulations assume the bootstrap world mimics the real one.** For new pairs, the "population" of each author's pairs is just its 3 observed pairs per factor. That is a coarse stand-in, and probably a narrow one, so the new-pairs result is the least certain here.
- **Both tests ran at single-panel size.** The pooled figures (20 ratings per model and version) use the same method but can't be checked at their own size.
- **Six real rerun events can't separate the estimators.** All of them passed that check.
- **The composite test's per-round limit decided it.** The current share passed overall (1.24) but not on the pilot (1.58). I kept the rule as set and didn't adopt it. Its relabelled figures are the same numbers, so nothing changes in practice.

## What changes

- **Wording:** judge-level shares are reported as "resampling support" (the share of judge resamples in which an author is first or last), not as the chance of the same result in a rerun. Where a report called them "reruns" (round 2b's "Haiku is last in 76% of reruns"), a note corrects it.
- **The summary-score combined share** keeps its number and gains a tested meaning: an estimate of the chance a replication with new pairs gives the same first or last place, with the caveats above.
- **No estimator or script changes,** and no committed number changes.
