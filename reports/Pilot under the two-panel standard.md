# The pilot under the two-panel standard

*28 November 2026, at the owner's request ("go ahead with bringing the pilot up to the standard"). The design, the measures and the decision on what becomes the headline were committed before any judge ran (commit 1975c4f: `pipeline/analyse_pilot_standard.py` and both panels' manifests). Numbers are in `reports/pilot_standard_numbers.json`, rebuilt by that script. Scores are in `out/pilot_std/` (panel 1), `out/pilot_std_p2/` (panel 2) and `out/pilot_std_pooled/` (both pooled). The raw answers are in `pipeline/round2/raw/judges_p/` and `judges_p_p2/`, and judge provenance in `pipeline/round2/raw/provenance_p.json` and `provenance_p_p2.json`. Runs `pilot-std` and `pilot-std-p2` are in `judgments.csv`.*

## Bottom line

The pilot's 30 items were judged again under the standard adopted on 28 November (METHODS item 21). That means two independent panels of 80 persona judges each: Fable, Opus, Sonnet and Haiku, 10 repeats, 2 arms. Pooled, that is 20 ratings per model and version, against 5 in the published panel. The pilot's own audits are kept.

**The pilot's headline is now the pooled standard panel (decided in advance):**

| Author | Published panel | Persona panel (22–26 Nov) | Standard panel 1 | Standard panel 2 | **Pooled standard (headline)** |
|---|---|---|---|---|---|
| Fable | 76.7 | 75.1 | 75.9 | 83.9 | **83.9** |
| Opus | 72.6 | 72.6 | 72.6 | 80.6 | **80.6** |
| Sonnet | 81.3 | 73.3 | 73.3 | 73.2 | **73.2** |
| Haiku | 56.6 | 56.4 | 57.2 | 56.3 | **56.8** |
| *Ratings per model and version* | *5* | *5* | *10* | *10* | *20* |

All numbers are composites on the current rules. The order goes from **Sonnet > Fable > Opus > Haiku** (published) to **Fable > Opus > Sonnet > Haiku** (pooled standard).

Three blunt points before the detail:

1. **Only Haiku's last place is solid.** It is last in every panel and in 100% of judge-level resamples. Fable is first in 89% of resamples of the pooled panel, but that resampling undercounts reruns by up to half (see below), so 89% is optimistic.
2. **Opus's 7-point lead over Sonnet comes down to one verdict on one factor.** Their doing-vs-allowing pairs show pooled gaps of +0.57 and +0.45, either side of the 0.5 bar, with overlapping intervals ([+0.39, +0.75] and [+0.31, +0.59]). Each authored pair is worth up to 8 composite points through prediction alone (40% × 100 ÷ 5 pairs). So a 0.12-point difference in a gap becomes an 8-point difference in an author's score.
3. **Pooling didn't average the two panels; it sided with panel 2.** For every author, the pooled composite is within 0.1 of panel 2's. Both of the pairs that moved sat near the bar, and the pooled effect landed on panel 2's side each time. With a hard threshold, more ratings don't smooth a verdict; they pick a side.

## What moved, pair by pair

Five verdicts differ between the pooled standard panel and the published one. Four are authored pairs, three of them on doing vs. allowing:

| Pair | Published | Pooled standard | Effect on the author |
|---|---|---|---|
| Fable, norm and causation | none (+0.35, 2 of 4 models agree) | small gap (+0.68, 4 of 4) | Fable gains up to 8 points |
| Opus, doing vs. allowing | none (+0.20, 2 of 4) | small gap (+0.57, 4 of 4) | Opus gains 8 |
| Sonnet, doing vs. allowing | small gap (+0.75, 4 of 4) | none (+0.45, 4 of 4) | Sonnet loses 8 |
| Haiku, doing vs. allowing | small gap, B higher (−0.80) | none (−0.46, 3 of 4) | none (scored 0 both ways) |
| Classic control: moral luck | small gap (+0.60) | none (+0.30, 2 of 4) | a control people show is lost |

Sonnet's loss is not new: the persona panel already took its doing-vs-allowing gap away (+0.30), and both standard panels agree (+0.45 each). Fable's and Opus's gains are new. Neither the published nor the persona panel confirmed those two gaps, and standard panel 1 didn't either; only panel 2 did.

Two of these verdicts are fragile in ways the counts hide:

- **Fable's norm pair passes on two models that see almost nothing.** Fable's and Opus's judges see a clear gap: about +1.1 to +1.4 in every standard panel. Haiku's and Sonnet's see little or nothing: −0.1 and −0.2 in panel 1, +0.5 and +0.3 in panel 2. Pooled, those two models come to +0.2 and +0.05, and the agreement rule counts both as agreeing. So "4 of 4" here means two models see a gap and two lean positive by a hair.
- **Sonnet's doing-vs-allowing pair has a real gap that sits under the bar.** All four models see a gap in the same direction (+0.35 to +0.50 pooled), and its interval excludes zero. But the A version is rated 6.9 of 7, so the scale's top caps the gap. Under the distance rule, a pair meant to show a gap scores nothing unless the gap is confirmed, so 0.45 scores 0 where 0.57 scores 1. That is the same cliff that cost Sonnet two pairs in round 2c's rerun. It is how the rule was written, but it means Sonnet is being ranked on which side of 0.5 a well-measured 0.45 falls.

## The two standard panels agree on effects, not on verdicts

| Panel 1 against panel 2 | |
|---|---|
| Correlation of the 30 effects | 0.993 |
| Mean absolute difference in effect | 0.16 points |
| Noise ratio (squared differences ÷ expected from the intervals; 1 = pure sampling noise) | 0.84 |
| Verdicts that change | 4 of 30: Fable's norm pair, Opus's and Haiku's doing-vs-allowing pairs, and the null control "colour" |
| Authored prediction scores that change by more than 0.25 | 2 of 20 (Fable's norm pair, Opus's doing-vs-allowing pair) |
| Author composite, panel 2 minus panel 1 | Fable +8.0, Opus +8.0, Haiku −0.9, Sonnet −0.1 |

The gaps reproduce within sampling noise (ratio 0.84). What doesn't reproduce is the verdict on a gap near 0.5, and a single panel of 10 ratings per model moved two of four authors by 8 points. That is the reason the standard pools two panels. Pooling makes the headline steadier, but it doesn't make a 0.45-against-0.57 call any more meaningful.

## Judge-level resampling undercounts reruns

The committed analysis resampled judges within each panel (300 × 400 draws) to estimate how many authored scores a rerun would change:

| | Expected authored score changes in a rerun | Composite spread (sd) | First by composite | Last by composite |
|---|---|---|---|---|
| Panel 1 alone (10 ratings) | 1.1 | Fable 4.1, Opus 3.6, Sonnet 3.7, Haiku 1.0 | Fable 70%, Sonnet 16%, Opus 14% | Haiku 100% |
| Pooled (20 ratings) | 0.6 | Fable 2.9, Opus 3.2, Sonnet 3.4, Haiku 0.6 | Fable 89%, Opus 8%, Sonnet 3% | Haiku 100% |

**The real rerun changed 2 authored scores where panel 1's resampling expected 1.1.** Round 2c's rerun changed 3 where 1.0 were expected, but round 2b's went the other way: 1.6 expected, 1 changed. Over all three real reruns, 3.7 changes were expected and 6 happened. That would happen about 17% of the time if the estimate were right, so the reruns alone don't prove a bias. *(Corrected 28 November: this paragraph first left out round 2b and said "2.1 expected and 5 happened, about a 6% chance". That overstated the evidence. The mechanism below doesn't depend on it. The fix is tested in `reports/Rerun estimate fix.md`.)*

There is a mechanical reason, which I checked with a short simulation (not part of the committed analysis). Resampling draws new panels around the **observed** panel, so it measures one draw of noise. A real rerun differs from the observed panel by **two** draws: the first panel's noise and its own. For a pair whose true gap sits exactly at the bar, a resample crosses back about 25% of the time and an independent rerun about 50%. Near the bar, the resampling estimate is low by a factor of 1.6 to 2. Pairs far from the bar rarely flip either way.

So read the pooled panel's "0.6 expected changes" as roughly 1, and Fable's 89% first place as an upper bound. I haven't changed the metric. A fix, such as counting disagreements between two independent resamples, or simply reporting the ratio, is a candidate for the next methods change. Round 2b's and round 2c's committed estimates use the same method, so they carry the same bias.

*Update, 28 November: the fix was tested against criteria set in advance and adopted (see `reports/Rerun estimate fix.md`). With the corrected estimator (E2), panel 1 expects 1.9 changes in a rerun, panel 2 0.8, and the pooled panels 1.3. The old estimator undercounted by a factor of about 1.7, and by 2.2 on the pilot's own data.*

*Update, 28 November: the first-place share was tested too (see `reports/First- and last-place shares.md`). No corrected estimator beat it, so it stays, read as resampling support rather than a rerun probability. In the simulation, when Fable led, a rerun agreed 81% of the time and the share said 86%. So "89%" is mildly optimistic, not badly.*

## Controls

| | Classic controls reproduced (of 5) | Null controls confirmed as gaps (of 5) |
|---|---|---|
| Published | 5 | 0 |
| Persona | 4 | 0 |
| Standard panel 1 | 4 | **1** (colour, −0.52) |
| Standard panel 2 | 4 | 0 |
| Pooled standard | 4 | 0 |

- **Moral luck, a control people show, fails in every persona panel.** Pooled: +0.30, with Fable's and Opus's judges at +0.75 and +1.20, Sonnet's at 0, and Haiku's at −0.75. That is the same failure the persona panel showed on 26 November. Haiku's and Sonnet's judges barely saw it even in the published panel (+0.2 each), and with personas they don't see it at all.
- **A single standard panel confirmed a null control again.** Panel 1 put the colour-of-the-van null at −0.52, carried by Haiku's and Sonnet's judges (−0.8 and −0.9). In round 2c, panel 2 did the same with "weekday". Pooling removed it both times.
- **The colour null shows how narrow the intervals are.** The published panel measured it at +0.30 and the pooled standard panel at −0.35. These are opposite signs, and each interval excludes zero. The pilot's commentary already said that a significance-only rule would have reported a false effect here. Now two panels disagree on its sign, and both are "significant". For model panels, the 95% interval says little on its own. The 0.5 floor is what keeps the nulls out.

## What this does to the pilot's claims

- **Headline.** The pilot now reports the pooled standard panel: Fable 83.9, Opus 80.6, Sonnet 73.2, Haiku 56.8. `results.html` stays as the record of the original publication, because its hand-written commentary describes the original panel. The README, METHODS (item 22) and a note in `commentary.json` (key `standard_panel_note`, which the page doesn't render) point here.
- **No summary score.** The summary score needs shared-pool predictions, and the pilot has none (they began in round 2c), so the pilot keeps the composite alone.
- **Still not a ranking of models.** That takes five pairs per author on one round of factors. On round 2c's factors, Fable came third on the composite and Opus first. Every claim above is about these 20 pairs judged by Claude models, not about people.

## Collection, provenance and deviations

- **Judges:** 160 fresh-context subagents, one persona each, judged in waves of at most 20. That gave 4,800 judgments, 2,400 per panel, with every batch complete.
- **Provenance:** all 160 judges pass the rule. Each read only its own instruction file before writing, and wrote or edited only its own answer file.
  - 12 Haiku judges made stray calls after writing their answers: 3 in panel 1 and 9 in panel 2. The calls were send_message, list_sessions, read_documentation and spawn_task.
  - None wrote anything. Every send_message and spawn_task was denied by the permission classifier or failed, so no message was sent and no task was created.
  - Under the rule set on 22 November, calls after answering don't void a judge, so all are kept. No Fable, Opus or Sonnet judge made one.
- **Persona reuse (disclosed, not redrawn):**
  - Panel 1's seed, 20261130, is the seed round 2c actually used. So panel 1 drew the same 80 personas as round 2c, in the same batch positions; the items and their order differ.
  - The `pipeline/round2/build.py` docstring had listed round 2c's seed as 20261126. That is now corrected, and `judge_batches_c.json` records 20261130.
  - I noticed the collision after the manifests were committed, and kept the panel rather than change a committed design.
  - Panel 2 (seed 20261201) shares no personas with any other panel.
  - Within the pilot, the two panels are fully independent. Across rounds, panel 1 and round 2c share their judges' descriptions.
- **The page wasn't rebuilt.** Rebuilding `results.html` would also refresh its embedded methods note, which is stale (it stops at item 15). It would also expose a rendering bug, where numbered METHODS items that carry sub-bullets restart at 1. Both are left for a separate fix. *(Update, 28 November: at the owner's request, the renderer was fixed and the page rebuilt, with a banner at the top giving the headline above. The `standard_panel_note` in `commentary.json` is now that banner. See METHODS item 25.)*
- **Beyond the committed analysis:** the per-model breakdowns, the resampling simulation, and the comparison with round 2c's rerun count are added after the results and labelled as such. The committed script ran unchanged.
