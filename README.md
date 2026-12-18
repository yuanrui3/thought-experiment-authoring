# Thought-experiment authoring (pilot)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24448806.svg)](https://doi.org/10.5281/zenodo.24448806)

**Status, 18 December 2026: the model-side work is done through the calibration delivery check; the human side is waiting for participants.** The human survey, on the pilot's 30 pairs, is built and tested, with a version for Prolific, but nobody has taken it. To run it, follow `docs/human-survey.md`.

A small benchmark: an author model gets one philosophical factor, writes a pair of
short scenarios that differ only in that factor, and predicts how readers will judge
them. A blind panel rates the scenarios, each judge seeing one version, and the pair
is scored on whether ratings split as predicted, on confounds, on originality and on
comprehension.

This release is a pilot of the pipeline. All authors and judges are Claude models. No human has judged the pairs yet, so the results show how a model panel responds, not how people do; a human run is the planned next step.

## Files

| File | What it is |
|---|---|
| `results.html` | Results page (open in a browser). It shows the pilot's original panel; a banner at the top gives the current two-panel headline, and the methods note at the bottom is current. |
| `METHODS.md` | One-page methods note: judgment calls, limitations, next steps. |
| `docs/prior-art.md` | Prior-art check and verdict. |
| `docs/control-references.md` | Check of the classic controls' references against their source papers. |
| `docs/human-survey.md` | How to run the human survey: what participants see, recruiting and costs, the commands for when answers come back, and the analysis plan fixed in advance (updated 17 and 18 December, before any human data; the plan is 40 people on Prolific). |
| `survey/survey.html` | The human survey as a single file. `survey/survey_page.html` is the same page for publishing. |
| `compare_panels.py` | Compares the human panel with the model panel once human data exists. |
| `reports/Mathematical analysis of the benchmark.md` | What the pilot data imply about factor choice, the prediction score, human sample sizes, the calibration bar and the survey design. Rebuilt by `pipeline/math_analysis.py`. |
| `reports/Calibration on public human data.md` | The model panel run on two public datasets with human ratings (OffTheRails, MoCa) and scored with the pilot's own gap rule: how often its verdicts match people's, factor by factor; plus two Gemini models as a second vendor. Numbers in `reports/calibration_numbers.json` and `reports/calibration_numbers_other_panels.json`, rebuilt by `pipeline/calibration/analyse.py`. |
| `reports/Statistical methods for vignette benchmarks.md` | Review of recent statistics (2023–2026) that could fix the problems the analysis found, with each citation's verification status. |
| `vignettes.json` | All pairs, questions, predictions, authors, control references. |
| `judgments.csv` | One row per judge and scenario. |
| `audits.csv` | One row per auditor and pair (confounds, originality). |
| `score.py` | Recomputes every number and rebuilds `results.html`. |
| `report.py` | Page builder, called by `score.py`. |
| `commentary.json` | Hand-written findings and diagnoses shown on the page. |
| `annotations.json` | Hand-made flags for pairs that share a setting; they change no score. |
| `out/` | `pair_scores.csv`, `author_summary.csv`, `results.json` (the Claude panel). `out/gemini/`, `out/vendor_groups/` and `out/claude_plus_gemini/` hold the same files under the other panels, and `out/vendor_comparison.csv` sets them side by side. |
| `reports/Fixing the panel's overconfidence.md` | Whether giving judges participant personas, or more sampling noise, makes the model panel behave more like people on the public human data. Numbers in `reports/calibration_numbers_persona_noise.json`. |
| `reports/Prediction score change.md` | Why and how the prediction score changed on 22 November (distance to the predicted range, plus a requirement that a pair shows its gap), and what that does to the pilot. |
| `reports/Authors predicting people.md` | A human-grounded score that needs no new participants: author models predict what people answered in two public studies, scored against the real answers and against the model panels. Numbers in `reports/predict_humans_numbers.json`, rebuilt by `pipeline/predict_humans/analyse.py`. |
| `reports/Pilot rescored with persona judges.md` | The pilot rejudged by Claude models answering as described participants (run `persona` in `judgments.csv`; all four judge models since 26 November), compared with the published panel and with Gemini. Rebuilt by `pipeline/compare_persona_panel.py`. |
| `reports/Shared-pool prediction score.md` | The second score adopted on 25 November: every author predicts every item of a round in points, before judging, scored on other authors' pairs. Definition in `pipeline/shared_pool.py`; worked example on round 2b in `reports/shared_pool_round2b_numbers.json`. |
| `reports/Point predictions.md` | A sharper prediction target tested on data already collected: Haiku, Sonnet and Opus predict the round-2b gaps in points, blind, with the scoring and pass mark committed beforehand. On their own pairs Sonnet and Opus don't separate; on all 37 shared items Opus is clearly best. Numbers in `reports/point_predictions_numbers.json`, rebuilt by `pipeline/round2/point_predictions.py analyse`. |
| `reports/Agreement rule change.md` | Why and how the judge-agreement rule changed on 24 November (two-thirds of judge models instead of three-quarters), what it does to every panel, and what it costs on public human data. Numbers in `reports/agreement_rule_numbers.json` (rebuilt by `pipeline/compare_agreement_rules.py`) and `reports/calibration_numbers_two_thirds.json`. |
| `reports/First- and last-place shares.md` | Whether the first- and last-place shares quoted in the reports ("Fable is first in 89% of resamples") mean what readers take them to: the chance a rerun gives the same order. Two tests committed in advance, on composite ranks and on round 2c's summary score. No corrected estimator beat the current shares; they stay, as resampling support, and the summary score's combined share passes as a replication estimate. `pipeline/rank_estimate.py` and `pipeline/summary_rank_estimate.py`; numbers in `reports/rank_estimate_numbers.json` and `reports/summary_rank_estimate_numbers.json`. |
| `reports/Rerun estimate fix.md` | How many authored scores a rerun of a panel would change, estimated properly. The old estimate (resampled panels against the observed one) undercounted by a factor of 1.7. A corrected estimator (E2) was adopted on 28 November by a test set in advance, a known-truth simulation plus the three real reruns. `pipeline/rerun_estimate.py` (`validate` reruns the test; `estimate` gives the figure for any panel); numbers in `reports/rerun_estimate_numbers.json`. |
| `reports/Pilot under the two-panel standard.md` | The pilot judged again on 28 November under the two-panel standard: two new 80-judge persona panels (runs `pilot-std` and `pilot-std-p2`; 20 ratings per model and version pooled). The pilot's headline is now the pooled panel (Fable 83.9, Opus 80.6, Sonnet 73.2, Haiku 56.8); `results.html` stays as the original publication. Also shows that judge-level resampling undercounts reruns near the 0.5 bar. Scores in `out/pilot_std/`, `out/pilot_std_p2/` and `out/pilot_std_pooled/`; numbers in `reports/pilot_standard_numbers.json`, rebuilt by `pipeline/analyse_pilot_standard.py`. |
| `reports/More ratings per judge model.md` | Two panels per round, the standard since 28 November. Round 2c judged by a second, independent persona panel (run `round2c-p2`; 20 ratings per model and version pooled), the first calibration of the four-model persona panel against people (Fable's persona judges added), and round 2c's pooled headline numbers. Scores in `out/round2c_p2/` and `out/round2c_pooled/`; numbers in `reports/round2c_panels_numbers.json` (rebuilt by `pipeline/round2/analyse_c_panels.py`), `reports/calibration_numbers_persona4.json`, `reports/shared_pool_round2c_pooled_numbers.json` and `reports/summary_round2c_pooled_numbers.json`. |
| `reports/Judge weighting test.md` | Weighting judge models by how well they track people on public human data, tested on 26 November against criteria committed beforehand, scored out of sample. It failed and was not adopted. It also compares the four agreement rules tried so far. Rebuilt by `pipeline/test_judge_weights.py`; numbers in `reports/judge_weights_numbers.json` and `reports/calibration_numbers_weighted.json`. |
| `reports/Ceiling abstention test.md` | The "cheaper fix" for the ceiling veto (judge models at the scale's top or bottom abstain), tested on 26 November against criteria committed beforehand, on public human data and on every scored panel. It failed and was not adopted. Rebuilt by `pipeline/test_ceiling_abstain.py`; numbers in `reports/ceiling_abstain_numbers.json` and `reports/calibration_numbers_ceiling_abstain.json`. |
| `reports/Summary score.md` | The summary score adopted on 26 November: composite and shared-pool score with equal weight, from round 2c on, with joint judge- and item-level error bars and a sensitivity check on the weights. Definition and rebuild in `pipeline/summary_score.py`; numbers in `reports/summary_round2c_numbers.json`. |
| `reports/Round 2c Fable joins.md` | Round 2c: Fable writes nine pairs on the contested factors; all 36 authored pairs and 10 controls judged together by an 80-judge persona panel with all four Claude models; every author scored on both the composite and the shared-pool prediction score. Pairs in `round2/vignettes_c.json`; run `round2c`; scores in `out/round2c/`; numbers in `reports/round2c_numbers.json` (rebuilt by `pipeline/round2/analyse_c.py`) and `reports/shared_pool_round2c_numbers.json` (rebuilt by `pipeline/shared_pool.py score`). |
| `reports/Round 2b two panels.md` | Round 2b judged again by a second, independent persona panel (run `round2b-p2`): panel-to-panel agreement, a noise-ratio test that corrects the round-2b report, judge-level resampling, and the pooled two-panel author scores. Scores in `out/round2b_p2/` and `out/round2b_pooled/`; numbers in `reports/round2b_panels_numbers.json`, rebuilt by `pipeline/round2/analyse_panels.py`. |
| `reports/Round 2b three pairs per factor.md` | Round 2b: Haiku, Sonnet and Opus each wrote two more pairs per new factor; all 27 judged together by a second persona panel. Author order on three pairs per factor, a permutation test, rerun fragility, and a test-retest that corrects round 2. Pairs in `round2/vignettes_b.json`; run `round2b`; scores in `out/round2b/`; numbers in `reports/round2b_numbers.json`, rebuilt by `pipeline/round2/analyse_b.py`. |
| `reports/Round 2 contested factors.md` | Round 2: three contested factors (inevitable harm, knowledge and causation, luck and wrongness) replace the pilot's three easy ones. New pairs from Haiku, Sonnet and Opus, new classic controls anchored to public human data, a persona panel, a test-retest on the reused pairs and a rerun-fragility check. Pairs in `round2/vignettes.json`; run `round2` in `judgments.csv` and `audits.csv`; scores in `out/round2/`; numbers in `reports/round2_numbers.json`, rebuilt by `pipeline/round2/analyse.py`. `pipeline/round2/` holds the builder (brief, controls, batches, provenance check, ingestion) and the raw answers. |
| `reports/API delivery check.md` | Whether how judges are delivered changes their ratings, tested on 12 December with paid Claude API calls, with design and verdict rules committed first. The same 80 pilot batches sent as bare API calls match the subagent panels (no delivery effect), but one scenario per call changes Haiku's, Sonnet's and Opus's item gaps beyond noise (batching effect). Fable, added afterwards, keeps its item ordering but its gaps shrink by 0.20 points (also a batching effect). No score changes. Design and code in `pipeline/api_delivery.py`; runs `pilot-api`, `pilot-api-single` and `pilot-api-single-fable`; Fable's numbers in `reports/api_delivery_fable_numbers.json`; scores in `out/pilot_api/` and `out/pilot_api_single/`; numbers in `reports/api_delivery_numbers.json`. An exploratory breakdown of which items drive the batching effect, added afterwards, is rebuilt by `pipeline/api_delivery_drivers.py` into `reports/api_delivery_drivers_numbers.json`. |
| `reports/Calibration delivery check.md` | Whether persona judges reading one story per API call are closer to people than batched judges, tested on 12 December on the OffTheRails and MoCa human data with paid Claude API calls, design and verdict rules committed first. By the fixed rule, single-story judging is closer, narrowly (19% less squared error), all of it on OffTheRails; an exploratory breakdown puts the gain on one contrast between different stories, while on near-minimal pairs it is no better and the verdicts don't improve. No score changes. Design and code in `pipeline/calibration/api_delivery_cal.py`; calls and answers in `pipeline/calibration/api_cal/`; numbers in `reports/calibration_delivery_numbers.json` and `reports/calibration_delivery_explore_numbers.json`. |
| `reports/Pilot rescored with Gemini.md` | The pilot rescored with two Gemini models as a second judge group: where the vendors agree, where they differ, and how the author ranking moves. Rebuilt by `pipeline/compare_vendor_panels.py`. |
| `pipeline/` | How the data was produced: author brief, controls, batch randomisation, panel scripts, ingestion, raw outputs; the survey generator, its private key (`survey_manifest.json`) and `ingest_survey.py`. `pipeline/calibration/` holds the calibration run: batch and recognition builders, the panel's answers, judge provenance and the analysis. `pipeline/predict_humans/` builds and scores the "predict the people" task (predictions, provenance, analysis). `pipeline/api_panel.py` runs another vendor's models as judges through an API (manifest `batches_gemini.json`, answers in `raw/panel_gemini/`). |

## Rerun

```bash
python3 score.py
```

Python 3.9 or later, standard library only. Options: `--run` (which `run_id` to
score; several separated by commas), `--audit-run` (which run's audits to use, by
default the same), `--out`, `--no-report`, `--boot` (bootstrap resamples), `--seed`,
`--prediction-rule` (`distance`, the current rule, or `classes`, the pilot's original
rule; see `reports/Prediction score change.md`), `--agreement-rule` (`two_thirds`, the
current rule, or `three_quarters`, the pilot's; see `reports/Agreement rule change.md`).
`judgments.csv` holds the Claude panel as run `main`, the Gemini panel as run
`gemini`, the persona panel as run `persona` and round 2 as run `round2` (score it with `--vignettes round2/vignettes.json --run round2 --audit-run main,round2`) and round 2b as runs `round2b` and `round2b-p2`, two panels on the same pairs (`--vignettes round2/vignettes_b.json --run round2b --audit-run main,round2,round2b`; `--run round2b-p2` for the second panel, `--run round2b,round2b-p2` for both pooled), and the pilot under the two-panel standard as runs `pilot-std` and `pilot-std-p2` (`--run pilot-std,pilot-std-p2 --audit-run main` for the pooled headline); the default scores `main` only. To refresh the page's side-by-side section
after either panel changes, run `python3 pipeline/compare_vendor_panels.py`, which
rescores both panels and rebuilds `results.html`.

## Adding judges or authors

- **More judges (another vendor's model, or people):** append rows to `judgments.csv`.
  Set `judge_type` (`llm` or `human`), `judge_vendor`, `judge_model`, a `judge_group`
  (the stratum that gets equal weight, for example `openai/<model>` or
  `human/prolific-us`) and a unique `judge_id` per rater. A judge must never see both
  versions of a pair; `score.py` checks this. `pipeline/api_panel.py` does all of this for
  any model behind an OpenAI-compatible endpoint, with the Claude judges' prompt and a
  spending cap.
- **More authors:** add pairs to `vignettes.json` with a new `author` block and
  collect judgments for them.
- **More auditors:** append rows to `audits.csv`.

## Licence

MIT. See `LICENSE`. It covers the code, the data files and the documentation in this repository.
