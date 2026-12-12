# API delivery check: bare API judges match the subagent panels; one scenario per call does not

*12 December 2026, a paid run the owner approved on 7 December and asked to start on 12 December, with a budget of $16.70. The design, the budget gates and the verdict rules were committed before any call (commit b5f5d01; key fix e98293f): see the docstring of `pipeline/api_delivery.py`. Numbers are in `reports/api_delivery_numbers.json`, built by `python3 pipeline/api_delivery.py analyse`. An exploratory breakdown of the batching effect by item, added afterwards, is in `reports/api_delivery_drivers_numbers.json` (`pipeline/api_delivery_drivers.py`). The call records, answers and spend ledger are in `pipeline/round2/raw/api_p/`. The new judgments are in `judgments.csv` as runs `pilot-api` (B) and `pilot-api-single` (C), and their `score.py` outputs are in `out/pilot_api/` and `out/pilot_api_single/`.*

## Bottom line

**Q1, the agent wrapper: no detectable delivery effect.** The same 80 batches, sent as bare Messages API calls with no tools and no Claude Code prompt, give the same item gaps as the subagent panels. They agree with panel 2 as well as panel 1 does.

**Q2, batching: a batching effect for all three models tested (Haiku, Sonnet, Opus).** Asked about one scenario per call, each model's item gaps move away from its own batched answers by two to five times what panel-to-panel noise allows. The overall size of the gaps does not shift. It is which items get the bigger gaps that changes. **Fable, added afterwards at the owner's request, shows a batching effect too, by the other route.** Its item ordering holds (noise ratio 1.4× its reference), but its gaps shrink by 0.20 points [−0.38, −0.04] when it reads one scenario at a time (see the addendum).

**As fixed in advance, no score, verdict or headline changes.** The pilot's headline stays the pooled two-panel subagent result: Fable 83.9, Opus 80.6, Sonnet 73.2, Haiku 56.8. Whether future rounds use API judges is the owner's decision.

| Question | Test (fixed in advance) | Result | Verdict |
|---|---|---|---|
| Q1 wrapper | NR(B, A2) < 1.5 | 0.92 | ✓ |
| | corr(B, pooled A) ≥ 0.97 | 0.995 | ✓ |
| | no magnitude shift ≥ 0.15 with interval excluding 0 | −0.04 [−0.11, +0.03] | ✓ |
| | | | **no detectable delivery effect** |
| Q2 batching, Haiku | NR(C, B) ≥ 2 × NR(A1, A2) | 1.90 against 2 × 0.87 = 1.74 | **batching effect** |
| Q2 batching, Sonnet | | 3.83 against 2 × 0.76 = 1.52 | **batching effect** |
| Q2 batching, Opus | | 2.39 against 2 × 0.82 = 1.64 | **batching effect** |

*NR is the noise ratio: the sum of squared gap differences over the sum of the two squared standard errors. Around 1 means the two sets differ only by sampling noise. A1 and A2 are the subagent standard panels `pilot-std` and `pilot-std-p2`. Pooled A is both together.*

## What was run

| Stage | Calls | What | Spend (ledger, list price × 1.25) |
|---|---|---|---|
| smoke | 14, synchronous | 8 batched judges (repeat 1, all models) and 6 single scenarios | $0.49 |
| batched (B) | 72, Batches API | the other 72 of A1's 80 judges: same personas, batches, order and versions | $2.11 (projected $2.12) |
| single-sh (C) | 1,196 + 1 retry | Sonnet and Haiku, one scenario per call, same judges and versions as B | $1.03 (projected $1.03) |
| single-opus (C) | 598 | Opus, the same way | $2.24 (projected $2.09) |
| **Total** | **1,881 attempts** | | **$5.86 of $16.70** |

- **Everything in the design ran.** All 80 batched judges answered, including Fable's 20, so the fallback without Fable was not needed. The single-scenario panel covers Haiku, Sonnet and Opus (600 scenarios each). The design leaves Fable out of C.
- **No refusals, no API errors, no missing judges or scenarios.** Every attempt ended normally.
- **One retry:** a Haiku single call (`C__pil-haiku-r8-x__02`) answered as item 1 instead of item 2. That counts as an invalid answer, and it was retried once, as the design says. The retry was valid.
- **Opus's single stage cost 7% more than projected** ($2.24 against $2.09). It was well inside the cap.
- **Spend is accounting spend:** list prices of 3 November × 1.25, so the actual bill should be about $4.69.

## Q1: the wrapper

The 30 pilot items' gaps, each computed with `score.py`'s rules, on all four judge models:

| Comparison | Correlation | Mean abs. difference | Noise ratio | Verdict changes | Authored scores changing > 0.25 |
|---|---|---|---|---|---|
| A1 vs A2 (reference) | 0.993 | 0.158 | 0.85 | 4 | 2 |
| B vs A1 | 0.995 | 0.142 | 0.62 | 4 | 1 |
| B vs A2 | 0.992 | 0.177 | 0.92 | 2 | 1 |
| B vs pooled A | 0.995 | 0.137 | 0.75 | 3 | 1 |

- **B sits as close to the subagent panels as they sit to each other.** Against A2, which shares no personas or orders with it, the noise ratio is 0.92, against 0.85 between the two subagent panels. Against A1 it is lower (0.62), as expected: same personas, same order.
- **No magnitude shift.** Mean |gap| over the 25 authored and classic items is 0.04 points smaller under B than under pooled A [−0.11, +0.03], and the same as A1 (+0.00 [−0.07, +0.07]).
- **The verdicts that change are the usual near-threshold pairs.** Against pooled A, three change:

| Pair | B | Pooled A | A1 | A2 |
|---|---|---|---|---|
| Opus, doing vs allowing (greenhouse) | +0.43, no gap | +0.57, gap | +0.40 | +0.75 |
| Haiku, doing vs allowing (acid vent) | −0.52, gap (opposite to prediction) | −0.46, no gap | −0.37 | −0.55 |
| Classic moral luck (unchecked brakes) | +0.60, gap, 3 of 4 models | +0.30, no gap, 2 of 4 | +0.18 | +0.43 |

*From `out/pilot_api/pair_scores.csv`, `out/pilot_std*/pair_scores.csv`. B's gaps lie between A1's and A2's on the two authored pairs. The moral-luck control is the exception: B confirms it, which no persona panel on the pilot had done before (METHODS item 22: "fails in every persona panel"). One panel confirming a control near the floor is the same kind of flip, not evidence that API judges see it better.*

- **No null control is confirmed under B.** The largest null is +0.45 ("name"), with 3 of 4 models agreeing.
- **Comprehension:** 99.1% under B, 99.5% under A1 and 99.4% under A2.

### Rating profiles

| Model | Mean rating B / A1 / A2 | Share at 1 or 7, B / A1 / A2 | Cells with all ratings identical, B / A1 / A2 |
|---|---|---|---|
| Fable | 4.96 / 4.98 / 4.93 | 21% / 22% / 20% | 0% / 5% / 7% |
| Opus | 4.92 / 4.85 / 4.88 | 18% / 15% / 17% | 12% / 13% / 10% |
| Sonnet | 4.51 / 4.44 / 4.55 | 10% / 10% / 12% | 2% / 15% / 8% |
| Haiku | 4.50 / 4.72 / 4.96 | 18% / 16% / 21% | 0% / 0% / 2% |

- **Fable, Opus and Sonnet rate on average as they do as subagents.** Their mean ratings fall within the two subagent panels' range or at most 0.04 points outside it (Opus), and their shares at the scale's ends at most 1 point outside it.
- **Haiku rates lower as a bare call:** 4.50, against 4.72 and 4.96. The two subagent panels already differ by 0.24, so this is about one panel-to-panel spread, and it is a level shift on both versions: Q1's gaps don't show it.
- **Bare calls repeat themselves less.** All of a model's ratings in a cell are identical in 0% of Fable's cells under B (5% and 7% under A), and 2% of Sonnet's (15% and 8%). Opus and Haiku don't change. This works against the limitation "repeats are not people", but the shares are small to begin with.

### Author composites under B

| Author | B (API, batched) | A1 | A2 | Pooled A (headline) |
|---|---|---|---|---|
| Fable | 83.4 | 75.9 | 83.9 | 83.9 |
| Opus | 72.4 | 72.6 | 80.6 | 80.6 |
| Sonnet | 73.3 | 73.3 | 73.2 | 73.2 |
| Haiku | 57.2 | 57.2 | 56.3 | 56.8 |

- **B reproduces A1's composites for Opus, Sonnet and Haiku to within 0.2,** and A2's for Fable. The order is Fable, Sonnet, Opus, Haiku, which differs from the headline only in Sonnet and Opus. That swap is the greenhouse pair's verdict, 0.43 against a 0.5 bar. The two subagent panels already disagreed on it (0.40 and 0.75).
- **This is one more single panel, and it shows the same near-threshold fragility** that made two panels the standard (METHODS item 21). It is not a reason to move the headline, and by the rule fixed in advance it doesn't.

## Q2: one scenario per call

Each model alone: its own item gaps under C (single scenario) against B (the same judges, personas and versions, batched), with standard errors from resampling that model's 20 judges. The reference is the same model's two subagent panels against each other.

| Model | Scenarios | NR(C, B) | NR(A1, A2) | Ratio | Correlation C vs B | Magnitude C − B | Verdict |
|---|---|---|---|---|---|---|---|
| Haiku | 600 | 1.90 | 0.87 | 2.2× | 0.817 | +0.22 [−0.12, +0.56] | batching effect |
| Sonnet | 600 | 3.83 | 0.76 | 5.0× | 0.908 | +0.03 [−0.28, +0.35] | batching effect |
| Opus | 600 | 2.39 | 0.82 | 2.9× | 0.956 | −0.05 [−0.28, +0.17] | batching effect |

- **All three verdicts come from the noise ratio, none from magnitude.** No model's average gap size shifts detectably, but its item-by-item gaps differ from its batched gaps by more than twice the panel-to-panel noise. The reference is conservative: C and B share personas and versions, which should make them *more* alike than two independent panels.
- **Haiku is the closest call** (1.90 against a threshold of 1.74), and its gaps correlate only 0.82 with its batched gaps.
- **Which items drive it** differs by model; see the exploratory section below.
- **Profiles under C:** mean rating Haiku 4.74, Sonnet 4.81, Opus 5.00, each 0.08 to 0.30 points above its batched mean. 13% to 22% of ratings are at 1 or 7. Comprehension is 99.7% to 100%.
- **What it means:** reading a scenario among 29 others changes how a model rates it, beyond noise, though not on average. Every panel in this benchmark was batched, so their gaps carry this context effect. Q1 says the Claude Code wrapper is not the issue; the batch is. Which delivery is closer to people is not something this test can say.

Not pre-registered, for context only: `score.py` on the single-scenario panel (three judge models, no Fable, `out/pilot_api_single/`) gives Fable 84.0, Opus 72.7, Sonnet 65.3, Haiku 53.7. Sonnet's and Haiku's lower composites come from doing-vs-allowing pairs losing their gaps; for example, Haiku's acid-vent pair goes from −0.52 under B to +0.17. These composites are not comparable to the four-model ones and change nothing.

## Exploratory: which items drive the batching effect

*Not pre-registered. Added on 12 December at the owner's request, after the analysis above had run. It changes no verdict. Rebuilt by `python3 pipeline/api_delivery_drivers.py`; numbers in `reports/api_delivery_drivers_numbers.json`.*

Each item's share of a model's NR(C, B) is its squared gap difference over the summed squared standard errors, so the shares add up to the noise ratio. This script resamples on its own random stream, so its noise ratios differ slightly from the pre-registered ones: Haiku 1.87 (1.90 above), Sonnet 3.87 (3.83), Opus 2.34 (2.39).

**There is no single pattern. Each model has its own few items, and the top three items make up 39% (Haiku), 51% (Sonnet) and 40% (Opus) of each noise ratio.** Gaps grow on some items and shrink on others, which is why no magnitude shift shows. Gaps below are that model alone, 10 ratings per version.

**Haiku: the knowledge-vs-luck factor.** Asked one at a time, all five knowledge-vs-luck pairs get bigger gaps, by 1.36 points on average. That factor alone gives 0.81 of the 1.87.

| Item | B (batched) | C (alone) | A1 / A2 | Share of NR |
|---|---|---|---|---|
| Opus, knowledge vs luck | +1.4 | **+3.6** | +2.1 / +1.9 | 0.34 |
| Fable, knowledge vs luck | +0.7 | **+2.5** | +1.5 / +0.3 | 0.23 |
| Opus, intent vs accident | +4.2 | **+2.7** | +4.2 / +4.4 | 0.16 |
| Classic knowledge vs luck | +0.5 | **+2.0** | +0.7 / +1.1 | 0.16 |
| Haiku, moral luck | −0.8 | **+0.6** | −0.5 / −1.1 | 0.14 |

**Sonnet: spread across factors, mostly gaps that grow.** Intent vs accident and knowledge vs luck give 1.28 and 1.29 of the 3.87.

| Item | B (batched) | C (alone) | A1 / A2 | Share of NR |
|---|---|---|---|---|
| Opus, knowledge vs luck | +1.8 | **+3.6** | +2.6 / +2.7 | 0.73 |
| Classic intent vs accident | +3.4 | **+5.2** | +3.8 / +3.2 | 0.73 |
| Haiku, norm and causation | +2.8 | **+1.3** | +2.5 / +2.4 | 0.51 |
| Classic knowledge vs luck | +0.8 | **+2.1** | +1.2 / +1.6 | 0.38 |
| Haiku, intent vs accident | +3.6 | **+4.8** | +4.1 / +3.7 | 0.32 |

**Opus: Haiku's pairs and the norm-and-causation factor** (0.90 of the 2.34). Opus's knowledge-vs-luck gaps shrink a little (−0.34 points on average), the opposite of Haiku and Sonnet.

| Item | B (batched) | C (alone) | A1 / A2 | Share of NR |
|---|---|---|---|---|
| Haiku, doing vs allowing (acid vent) | −0.4 | **+0.9** | −0.8 / −0.5 | 0.41 |
| Haiku, norm and causation | +2.2 | **+1.1** | +2.1 / +2.1 | 0.29 |
| Fable, intent vs accident | +3.7 | **+2.7** | +3.6 / +3.7 | 0.24 |
| Opus, norm and causation | +2.6 | **+3.6** | +3.3 / +3.1 | 0.24 |
| Fable, norm and causation | +0.7 | **+1.5** | +1.3 / +1.1 | 0.15 |

- **The single-scenario answers are mostly the outlier, not B.** Of the items that carry more than 0.1 of a model's noise ratio, the single-scenario gap lies outside B, A1 and A2 alike on all 9 for Sonnet, all 8 for Opus and 6 of 8 for Haiku. Haiku's two exceptions are the classic moral-luck control and the "paraphrase" null, where B is the odd one out. B mostly sits with the subagent panels, as Q1 found.
- **Two of Haiku's pairs move for both Sonnet and Opus.** Its norm-and-causation pair shrinks, by 1.5 points for Sonnet and 1.1 for Opus. Its acid-vent pair moves towards or past zero, by +0.8 and +1.3. This is why the acid-vent pair goes from −0.52 under B to +0.17 in the single-scenario scores above. For Haiku itself, neither pair moves much (−0.3 and −0.1).
- **Nulls barely contribute.** Null controls give 0.04 of the noise ratio for Sonnet and Opus. For Haiku they give 0.20, mostly from two nulls: "paraphrase" (+1.3 batched, +0.1 alone) and "colour" (−0.7 batched, +0.4 alone).
- **Read single items with care.** With 10 ratings per version, any one item's gap is noisy, and choosing the largest contributors after the fact overstates them. The firmer findings are the factor-level pattern (all five of Haiku's knowledge-vs-luck pairs move the same way) and the agreement across models (Haiku's two pairs under Sonnet and Opus). Why the batch has these effects, such as contrast with neighbouring scenarios, was not tested.

## Bug fix

**One bug was fixed in `pipeline/api_delivery.py`, with no change to the design.** An offline dry run with the script's fake client, before the paid stages, showed that `analyse` would crash if stage single-opus did not run. The smoke test's two Opus single scenarios would sit alone in run `pilot-api-single`, and `score.py` would divide by zero on a judge model with no ratings for most pairs. Q2 would also have compared Opus on no items.

The fix: a model counts in C, for both `score.py` and Q2, only if its single-scenario answers cover every pair in both versions. In the event single-opus ran, so the fix excluded nothing (`C_models_excluded_incomplete` is empty). It is recorded in commit 732acd2. Nothing else in the script, the prompts, the batch texts, `score.py` or any existing score was changed.

## Addendum: Fable's single-scenario panel (12 December)

*Run at the owner's request after seeing the results above: "go ahead with the single-scenario panel for Fable too". The addendum to the design (C-F, same prompts, settings, retry rule, budget cap and verdict rule as C) was committed in 21464c1 before any Fable single call. Numbers are in `reports/api_delivery_fable_numbers.json`, built by `python3 pipeline/api_delivery.py analyse-fable` (seed 20261212). The answers are run `pilot-api-single-fable` in `judgments.csv`. Nothing above was recomputed.*

**What ran.** A1's 20 Fable judges, with the same personas and versions as B, one scenario per call: 2 synchronous smoke calls, then 598 through the Batches API. All 600 scenarios were answered, and every call ended normally. There were no refusals, no API errors, no retries, no missing scenarios and no bug fixes.

**Q2, Fable: batching effect, but by the other route.**

| Model | Scenarios | NR(C, B) | NR(A1, A2) | Ratio | Correlation C vs B | Magnitude C − B | Verdict |
|---|---|---|---|---|---|---|---|
| Fable | 600 | 0.90 | 0.63 | 1.4× | 0.969 | −0.20 [−0.38, −0.04] | batching effect |
| Haiku *(above)* | 600 | 1.90 | 0.87 | 2.2× | 0.817 | +0.22 [−0.12, +0.56] | batching effect |
| Sonnet *(above)* | 600 | 3.83 | 0.76 | 5.0× | 0.908 | +0.03 [−0.28, +0.35] | batching effect |
| Opus *(above)* | 600 | 2.39 | 0.82 | 2.9× | 0.956 | −0.05 [−0.28, +0.17] | batching effect |

- **Fable's item-by-item gaps hold up when it reads one scenario at a time.** Its noise ratio is 1.4 times its panel-to-panel reference, under the 1.5× bar for "no detectable" and well under the 2× bar for an effect. Its correlation with its batched gaps (0.969) is the highest of the four models.
- **But its gaps shrink overall.** Over the 25 authored and classic items, Fable's mean |gap| is 0.20 points smaller alone than batched, and the interval excludes 0. That passes the fixed rule's magnitude test (|shift| ≥ 0.15, interval excluding 0), so the verdict is **batching effect**.
- **So all four models show a batching effect, but not the same one.** Haiku, Sonnet and Opus reshuffle which items get the bigger gaps while the overall size stays put. Fable keeps its ordering and shrinks the gaps. The interval's upper end (−0.04) is close to 0, so this verdict is less firm than Sonnet's or Opus's.
- **Rating profile, C-F against B:** mean rating 5.07 against 4.96 (+0.11, the same direction as the other three models). 22% of ratings are at 1 or 7, against 21%. Cells with all ratings identical: 0% under both.
- **Comprehension:** 100% (600 of 600).

**Context only, not a test, and it changes nothing:** `score.py` on all four models' single-scenario answers (`out/pilot_api_single_all/`) gives Fable 84.1, Sonnet 73.3, Opus 72.7, Haiku 53.7. With Fable as a fourth judge, Sonnet's composite comes back to its batched level (65.3 on three judges above). Like the three-model figures, these are not comparable to the headline.

**Spend.** This stage cost $4.16: the smoke test $0.03 and the batch $4.13 (projected $3.88, 6% over). The new total is **$10.02 of the $16.70 cap**, at list price × 1.25 (about $8.02 at list price).

## Caveats

- **One API panel.** B is a single 80-judge panel on A1's personas and orders. Its agreement with A2 is the real test, and that is one comparison of 30 items.
- **The wrapper test covers delivery, not reasoning effort.** The subagent judges of A1 and A2 ran at Claude Code's default settings (`effort` = `default` in `judgments.csv`; only the original 15 November panel ran at low effort). The API calls used each model's API default, with structured output. *(Corrected 12 December: this line first said the subagents ran at low reasoning effort.)* Q1 finds no difference, but it can't separate these parts of the wrapper from each other.
- **C changes two things at once:** one scenario per call, and the header reworded for one scenario (SINGLE_EDITS). The reword is minimal, but it is not zero.
- **Q2's thresholds are per model, with 20 judges each.** NR estimates on 30 items are noisy. Haiku's verdict is near its threshold; Sonnet's and Opus's are not.
- **No Fable under C, by design.** The batching question was open for Fable until the addendum above. There it was answered by a separate run (C-F), added after the other results were seen, though under a design committed before any Fable call.
- **Accounting prices.** All spend figures are list prices of 3 November × 1.25, as the design fixed. The bill can differ if prices changed.
