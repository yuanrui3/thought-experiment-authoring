# Calibration delivery check: one story per call is closer to people only where the batch exaggerated a different-story contrast

*12 December 2026, a paid run the owner approved on 12 December ("execute the plan"). The design, budget gates and verdict rules were committed before any call (commit d80cdeb): see the docstring of `pipeline/calibration/api_delivery_cal.py`. Numbers are in `reports/calibration_delivery_numbers.json`, built by `python3 pipeline/calibration/api_delivery_cal.py analyse`. Full calibration scoring of the new panels: `reports/calibration_numbers_api_single.json` and `reports/calibration_numbers_api_batched.json`. An exploratory breakdown, added after the analysis, is in `reports/calibration_delivery_explore_numbers.json`. Call records, answers and the spend ledger are in `pipeline/calibration/api_cal/`.*

## Bottom line

**By the fixed rule, the verdict is "single closer to people", narrowly.** I compared persona judges reading one story per API call with the same judges' batched answers from November, against human data. Single-story judging removes 19% of the batched panel's squared error to people's gaps, with a 95% interval of [1%, 33%].

- **The gain comes from one dataset.** On OffTheRails, single-story judging removes 36% [13%, 54%] of the error. On MoCa it removes 2% [−26%, +24%], which is no difference.
- **Within OffTheRails, it comes from one contrast** (exploratory). The means-vs-side-effect contrast, whose versions are different stories rather than one-sentence edits, loses 69% of its error. The batched panel exaggerated that contrast, and a judge reading one story at a time doesn't. On the two near-minimal factors, single-story judging is 32% worse [−93%, +11%].
- **The benchmark's verdicts don't improve.** Over both datasets, single-story judging confirms 12 gaps people back and 21 they don't, against 14 and 17 batched. On OffTheRails its gaps also track people's less well: correlation 0.35 against 0.53.

**The fixed rule's recommendation is to judge one story per call through the API in future rounds. I recommend against it for now.** The benchmark's pairs are near-minimal edits, and on near-minimal pairs single-story judging showed no gain in either dataset: OffTheRails' two clean factors and MoCa. It would cost about $15 per two-panel round. This part of my reading rests on the exploratory breakdown, which was not pre-registered. The decision is yours.

**No published score, verdict or headline changes.**

## What was run

| Panel | Judges | Delivery | Stories |
|---|---|---|---|
| P (existing, 22 and 26 November) | 40 persona judges: Haiku b01–b10, Sonnet b11–b20, Opus b21–b30, Fable b31–b40 | Claude Code subagents, one batch of 35 stories each | 1,400 |
| S (new) | The same 40, with the same persona, stories and conditions | One Messages API call per story | 1,400 |
| B (new, control) | The same 40 | One Messages API call per batch | 1,400 |

- **Stories:** 10 OffTheRails stories (two statements rated 1–5) and 25 MoCa stories (one yes/no question) per judge, from the calibration batches. I rebuilt them from the datasets at the recorded commits. The manifest and all 40 batch texts came out identical to what the November judges read.
- **Prompt:** the persona sentence the subagents got, with the file-handling sentences replaced as in the API delivery check. For S, the batch header is reworded for one story, and the story itself is word for word. OffTheRails stories keep both statements in one call.
- **Settings:** each model's default settings (no thinking or effort parameter), max_tokens 16,000, structured output, and no fallbacks.
- **Completion:** all 1,400 single-story calls and all 40 batched calls answered, with no refusals, errors or retries. Rescoring P with the patched scorer reproduces the published persona-panel numbers exactly.

## Results

### Primary: distance to people's gaps

I is the share of the batched panel's squared error to people's gaps that the other delivery removes; negative means farther from people. Intervals come from resampling OffTheRails scenarios (10) and MoCa story groups (25).

| Comparison | I, both datasets | OffTheRails (60 contrasts) | MoCa (85 pairs) | Verdict |
|---|---|---|---|---|
| **S against P** (primary) | **+0.19 [+0.01, +0.33]** | +0.36 [+0.13, +0.54] | +0.02 [−0.26, +0.24] | **single closer to people** |
| B against P (the wrapper) | +0.06 [−0.08, +0.18] | −0.02 [−0.18, +0.12] | +0.13 [−0.09, +0.34] | inconclusive |
| S against B (the batch alone) | +0.13 [−0.09, +0.27] | +0.38 [+0.17, +0.54] | −0.13 [−0.50, +0.10] | inconclusive |

- **Squared error, P to S:** OffTheRails 0.157 to 0.100, MoCa 0.150 to 0.147.
- **S against P meets the rule.** I is at least 0.10, the interval's lower end is above 0, and both datasets point the same way. The lower end (+0.01) is close to 0, and an interval from 10 scenarios is rough.
- **Attribution, by the fixed rule: unclear.** B against P is inconclusive rather than "no material difference", so the rule can't say the S–P gain is all batching. On OffTheRails the picture is clearer: the API wrapper changes nothing (−0.02), and the batch alone accounts for the gain (+0.38 against B).

**Per judge model, S against P** (each model's own gaps):

| Model | I | OffTheRails | MoCa |
|---|---|---|---|
| Fable | +0.26 [+0.11, +0.38] | +0.46 | +0.06 |
| Opus | +0.23 [+0.04, +0.36] | +0.51 | −0.04 |
| Sonnet | +0.17 [−0.16, +0.38] | +0.40 | −0.07 |
| Haiku | −0.21 [−0.84, +0.15] | −0.07 | −0.35 |

### Secondary: the calibration measures

| | P (batched subagents) | S (single API) | B (batched API) |
|---|---|---|---|
| **OffTheRails** correlation with people's gaps | 0.53 | **0.35** | 0.48 |
| Inflation (mean panel gap / mean human gap) | 1.74 | **1.29** | 1.61 |
| Confirmed gaps: backed by people / not backed / wrong sign | 8 / 8 / 1 | 5 / 10 / 0 | 9 / 13 / 1 |
| People's gap inside the panel's interval (of 60) | 42 | 43 | 37 |
| **MoCa** correlation with people's gaps | 0.29 | **0.40** | 0.35 |
| Inflation | 0.77 | 0.93 | 0.77 |
| Confirmed gaps: backed / not backed / wrong sign | 6 / 9 / 1 | 7 / 11 / 0 | 5 / 11 / 0 |
| People's gap inside the panel's interval (of 85) | 16 | 12 | 19 |
| **Both datasets:** backed / not backed | 14 / 17 | 12 / 21 | 14 / 24 |

- **On OffTheRails, single-story judging is closer in size and worse in order.** Its gaps are less exaggerated (inflation 1.29 against 1.74), but they track people's less well (correlation 0.35 against 0.53), and it confirms fewer real gaps.
- **On MoCa, it tracks people a little better** (0.40 against 0.29), but confirms more gaps people don't show.
- **Batching shift.** S's gaps differ from P's beyond what interval widths allow: noise ratio 1.29 on OffTheRails, correlation 0.79. B against P: noise ratio 0.43, correlation 0.93. MoCa's ratios (5.04 and 2.61) are not a reliable yardstick. Its answers are yes/no, with 5 per story per model and often unanimous, so the intervals run narrow.

**Rating profiles** (OffTheRails mean and SD on 1–5; MoCa share of "yes"):

| Model | P | S | B |
|---|---|---|---|
| Haiku | 2.27, 1.21; 69% | 2.73, 1.17; 53% | 2.53, 1.17; 71% |
| Sonnet | 2.73, 1.26; 66% | 2.81, 1.48; 73% | 2.69, 1.21; 68% |
| Opus | 2.90, 1.50; 62% | 2.96, 1.65; 64% | 2.90, 1.52; 56% |
| Fable | 2.92, 1.28; 55% | 3.00, 1.43; 60% | 2.90, 1.29; 51% |

Read one at a time, every model agrees a little more with the OffTheRails statements. Sonnet, Opus and Fable also spread their ratings more. Haiku's MoCa answers swing towards "no" (69% "yes" batched, 53% alone).

## Exploratory: where the gain comes from

*Not pre-registered. Added after the analysis above had run; it changes no verdict. Rebuilt by `python3 pipeline/calibration/api_delivery_cal.py explore`.*

OffTheRails has three factors. The calibration report found that its "means" and "side effect" versions are different stories, sharing about 30% of their words. The other two factors, evitability and action vs omission, are near-minimal edits (75–93% shared). Splitting the 60 contrasts that way:

| OffTheRails part | S against P | S against B | B against P |
|---|---|---|---|
| Means vs side effect (20 contrasts) | **+0.69 [+0.58, +0.83]** | +0.68 [+0.55, +0.83] | +0.02 [−0.22, +0.18] |
| Near-minimal factors (40 contrasts) | **−0.32 [−0.93, +0.11]** | −0.21 [−0.61, +0.12] | −0.09 [−0.35, +0.05] |

- **The batch causes the exaggeration of the means-vs-side-effect contrast; the wrapper doesn't.** Mean permissibility gap: people −0.07; batched subagents −0.53; batched API −0.60; single −0.16. Intention gap: people +0.20; batched +0.63 and +0.60; single +0.44. On this contrast single-story judging has fewer false positives (6 against 8), but also fewer hits (3 against 6).
- **On the near-minimal factors, single-story judging does no better.** It adds 4 false positives where the batched subagents had none, with the same 2 hits. All three panels still under-react to evitability on intention: people +0.34; P +0.11; S +0.07; B −0.01.
- **MoCa's pairs are near-minimal too** (at least 85% shared words), and there single-story judging made no difference (+0.02).
- **People in OffTheRails also judged batches of stories** (16 items each). So reading several stories is not in itself what separates the panel from people.

**What this means for the benchmark.** The authored pairs are near-minimal edits. On near-minimal pairs, in both datasets, single-story judging showed no gain. Its one clear gain is on a contrast between different stories, which the benchmark's pairs are not meant to be. This is the basis for my recommendation against switching.

## Spend

| Stage | Calls | Cost (list price × 1.25) | Projected |
|---|---|---|---|
| Smoke (synchronous) | 12 | $0.26 | — |
| Single-story (Batches API) | 1,392 | $3.92 | $2.56 |
| Batched control (Batches API) | 36 | $1.02 | $1.03 |
| **This check** | 1,440 | **$5.20** (about $4.16 at list price) | |
| **Total with the API delivery check** | | **$15.22 of $16.70** (about $12.18 at list price) | |

**The single-story stage ran 53% over its projection.** Each kind of call was projected from one smoke call, and those happened to answer without thinking (12–19 output tokens). In the batch, Fable and Opus often thought on the MoCa stories: 150 and 108 output tokens on average, up to 666. The batched control's gate allowed even a 2× overrun under the cap, and it came in on projection. Future projections should use more than one smoke call per kind.

## Caveats

- **One run of each delivery.** P was collected on 22 and 26 November, and S and B on 12 December, so model updates between those dates would show up as a delivery difference. B and S were collected on the same day.
- **Few clusters.** OffTheRails has 10 scenarios, and percentile intervals from 10 clusters tend to run narrow. The primary interval's lower end (+0.01) is close to 0.
- **Squared error rewards shrinking.** Where a panel exaggerates, smaller gaps score better even when their order is worse. That is what happened on OffTheRails.
- **Thinking was not controlled.** As in the API delivery check, no thinking parameter was sent. The models thought more on some single stories than they did when batched, so delivery and how much the model thinks are bundled together.
- **The breakdown by contrast type was chosen after seeing the results.** The split follows a property the calibration report documented on 22 November, not anything in these results. Even so, it is post hoc.
- **What would settle it.** The human survey on the benchmark's own pairs is ready but not run. The single-scenario answers for the pilot pairs from the API delivery check already exist (runs `pilot-api-single` and `pilot-api-single-fable`). Once the survey runs, both deliveries can be scored against people on the benchmark's own pairs at no extra cost.

## Rerun

Rebuild the batches as in `reports/Calibration on public human data.md` (moral-evals `e8e063a5979eeafa867018c29eba988e2297072b`, moca `1b61a20294247480d64675ceb19751ef4e1e878f`; pass `--manifest` to a scratch file so the committed manifest is not overwritten), then:

```bash
python3 pipeline/calibration/api_delivery_cal.py analyse --moral-evals ext/moral-evals --moca ext/moca
```

```bash
python3 pipeline/calibration/api_delivery_cal.py explore
```

The paid stages (`smoke`, `submit single`, `collect`, `submit batched`, `collect`) need `--batches jb` and an API key in `TE_BENCH_API_KEY`. They skip any call whose answer already exists.
