# Human survey: how to run it and how it will be analysed

Prepared on 15 November 2026 and brought up to date on 17 December 2026. Nobody has taken it yet. The human side of the project is waiting for participants.

## What it is for

One human run on the pilot's 30 pairs, to find out three things the model panels cannot tell us:

1. Do the authored pairs split **people's** judgments the way their authors predicted?
2. How far can the cheap model panel be trusted as a stand-in for people?
3. Which way of delivering scenarios to model judges gives gaps closer to people's: 30 in a batch, as every panel so far, or one per call? *(Added 17 December; see "Changes since 15 November".)*

The survey covers only the pilot's 30 pairs (`vignettes.json`). The pairs written in rounds 2 to 2c are not in it.

## What a participant sees

- A short introduction and one consent tick box. Adults only; a note that some scenarios describe accidents, injuries or deaths.
- Two optional questions (philosophy background, English reading).
- Up to 30 scenarios, one per screen, in random order. Each has the same two questions the model judges answered: a 1 to 7 judgment and a three-option factual question. No going back.
- They can stop at any point; what they have answered still counts.
- One optional closing question (did any scenario seem familiar), then a **completion code** and a short explanation of what the study was for.

Each participant sees one version of every pair. The page contains no pair names, authors, factors, predictions or answer keys.

Time: about 20 minutes for all 30. The scenarios are 41 to 145 words long, 90 on average.

## Try it yourself

The survey is published as a private page ("Everyday Judgments Study"; its link is kept out of this public repository). `survey/survey.html` is the same survey as a single file that opens in any browser.

- Answers stay in your browser and nothing is sent anywhere, so trying it is safe. Don't count your own run as data: you know what the study tests.
- Add `#reset` to the end of the address to start again on the same device.
- Add a form number, such as `#f01`, to see a particular version. Without one, the page picks a form at random.

## How answers reach you

Nothing is sent automatically. The participant copies the completion code (text starting `TE1-`, about 200 characters) and sends it to you.

This is deliberate. The publishing platform's data store accepts writes only from the owner and members of the owner's own workspace, so it cannot collect answers from outside volunteers. The code works for anyone who can open the page.

The code holds the answers, time per scenario, the three optional background answers and a random participant code. It holds no name, email, device or account information. The channel a code arrives by can tell you who sent it, so keep the codes in a file without names if you want the answers unlinked from people.

## Recruiting

### Option 1: people you know (free)

1. Share the published page (from its Share menu) or send `survey/survey.html`. Who can open the published page depends on your plan's sharing options.
2. **Keep the versions balanced.** There are 20 forms, `f01` to `f20`, in complementary pairs. Add the form to the end of the link, for example `…#f01`, and hand them out in order: first person `#f01`, second `#f02`, and so on, starting again after `#f20`.
3. People send their code back by whatever channel you invited them through.

Volunteers you know, or who have studied philosophy, are not a cross-section of readers. The background questions let the analysis check for that, not remove it.

### Option 2: a paid online panel

Prolific and CloudResearch Connect both work. Two things need setting up first, once you have picked the platform; neither is built yet:

1. **A place for codes to arrive.** A one-question online form (for example Google Forms or Microsoft Forms) with a long-answer box. The survey's last screen must then tell people to paste their code into that form, and show the platform's own short completion code so they get paid. That is a small change to the survey page.
2. **Balance.** Everyone on a panel gets the same link, so the page assigns forms at random. With 40 people, each version of a pair then gets roughly 16 to 24 ratings instead of exactly 20. The analysis copes with that. Exact balance would need the page to assign forms in order of arrival, which is another small change.

Set the study's time to 20 minutes and the pay at or above the platform's minimum. Restrict it to fluent English readers if the platform allows.

## How many people, and what it costs

| Complete responses | Ratings per version of each pair | What it supports |
|---|---|---|
| 16 | 8 | The minimum the analysis accepts; direction only, wide intervals |
| 24 | 12 | Whether model gaps line up with people's overall; most single-pair verdicts stay unclear |
| 40 | 20 | The same depth as one model panel; the smallest run that can test the panel pair by pair |
| 80 | 40 | The target named in the methods note |

These figures assume balanced forms. People who stop early count for the scenarios they answered.

**Cost for the 20-minute survey** (fees and minimums checked on 17 December 2026; check the platform's own calculator, including any VAT, before paying):

| People | Prolific at its minimum, £6/h: academic / standard fee | Prolific at its recommended £9/h, academic fee | Connect at its minimum, $7.50/h: academic / standard fee |
|---|---|---|---|
| 24 | £64 / £69 | £96 | $75 / $84 |
| 40 | **£107** / £114 | £160 | $125 / $140 |
| 80 | £213 / £228 | £320 | $250 / $280 |

- **Fees:** Prolific adds 33.3% to what participants are paid for academic and non-profit accounts and 42.8% for others. Connect adds 25% for academic and non-profit accounts and 40% for others. Connect has offered fee-free trials to new accounts, but its pages give conflicting terms.
- **Pay:** Prolific enforces at least £6 ($8) an hour and recommends £9 ($12); higher pay mainly makes a study fill faster. Connect's minimum is $7.50 an hour.
- **Recommendation: 40 people on Prolific at its minimum, £107 with an academic account.**
  - With 24 people, a pair's gap has to be about 1.4 points to show up, and 9 of the pilot's 20 authored gaps are smaller than that on the standard model panel. The bar for trusting the model panel would then fail on noise alone.
  - With 40 people the limit is about 1.05 points, and 6 of the 20 are smaller.
  - These limits assume people's ratings spread with a standard deviation of about 1.7 points, a typical figure for such scales that hasn't been measured here.
- **Starting with 24 and extending later** is cheaper up front (£64), but a rule for when to extend must be written down before anyone takes the survey. That rule isn't written yet.

Sources: [Prolific pricing (help centre)](https://researcher-help.prolific.com/en/articles/445239-what-is-your-pricing), [Prolific pricing page](https://www.prolific.com/pricing), [Connect project cost](https://connect-researcher-help.cloudresearch.com/hc/en-us/articles/5046181555732-Project-Cost), [Changes to Connect pricing](https://www.cloudresearch.com/resources/blog/changes-to-connect-pricing/), [Connect offer for new researchers](https://cloudresearch.com/connect-offer-researchers).

## When codes come back

Paste the codes into a text file, one per line (other lines are ignored), then run these in the project folder. Use `--group` to name where the people came from, and keep different sources in separate runs (for example `human-1` for volunteers and `human-2` for a panel).

```bash
python3 pipeline/ingest_survey.py codes.txt --run human-1 --group human/volunteers
```

```bash
python3 compare_panels.py --human-run human-1
```

```bash
python3 score.py --run human-1 --out out/human-1 --no-report
```

- **The first** adds rows to `judgments.csv` with `judge_type` "human" and writes `participants.csv`. A code that was cut or altered in copying fails its checksum and is reported, not ingested.
- **The second** compares people with the model panel. It writes `out/panel_comparison.csv` and `out/delivery_vs_people.json` and prints the summary: the analysis plan's primary results, whether the proposed bar is met, and the delivery comparison.
- **The third** scores the human panel alone with the same rules as the model panel.

The ingest-and-compare path was dry-run on invented participants on 15 November, in a scratch copy that was then deleted. The parts added on 17 December were dry-run with a model run standing in for people, also in a scratch copy. No invented data is in the project.

## Analysis plan, fixed before any human data

- **Same rules as the model panel.** A gap counts if it is at least 0.5 points and its 95% bootstrap interval excludes zero. People form one group, so the rule that judge models must agree does not apply to them. Size bins are unchanged for this run.
- **The model panel** is the pilot's current standard: the two persona panels pooled (runs `pilot-std` and `pilot-std-p2`), scored with the benchmark's current rules. The original November panel (run `main`) is reported for context.
- **Exclusions.** A participant is dropped if they answered at least five scenarios and got fewer than 80% of the factual questions right, or if their median time per scenario was under eight seconds. Results are also reported without exclusions.
- **Minimum data.** A pair is reported only with at least 8 human ratings per version.
- **Primary results.**
  1. Authored pairs whose predicted direction holds in people, overall and per author.
  2. Classic controls showing the expected direction in people; null controls showing a gap in people.
  3. Agreement between the panels: pairs on which both give the same verdict, the correlation of gaps across pairs, and the model gap per point of human gap.
  4. The delivery comparison (below).
- **Proposed bar for using the model panel alone** (yours to confirm before the data comes in; not confirmed yet): the panels give the same verdict on at least 24 of 30 pairs, the rank correlation of gaps is at least 0.7, and no null control shows a gap in people that the model panel missed. The script checks it only when all 30 pairs have enough human data.
- **Delivery comparison.** Batched: run `pilot-std` (80 subagent judges, 30 scenarios each). Single: runs `pilot-api-single` and `pilot-api-single-fable` (the same 80 judges, personas and versions, one scenario per API call, collected on 12 December).
  - The measure is the share of the batched panel's squared distance from people's gaps that single delivery removes: I = 1 − Σ(single gap − human gap)² / Σ(batched gap − human gap)², over the pairs with enough human data. The 95% interval comes from 4,000 resamples of pairs (seed 20261217).
  - The verdict is "single closer to people" if I ≥ 0.10 and the interval's lower end is above 0; "batched closer to people" if I ≤ −0.10 and the upper end is below 0; "no material difference" if the interval lies within ±0.15; otherwise "inconclusive". The thresholds are the ones the calibration delivery check used.
  - Also reported for each delivery: correlation and rank correlation with people's gaps, pairs with the same verdict as people, and inflation (mean model gap size / mean human gap size), for all pairs and for the authored pairs. The batched API panel (`pilot-api`) and `main` are shown for context.
  - Consequence: if single delivery is closer to people on these pairs, that supports judging one scenario per call in future rounds (about $15 of API credit per two-panel round). Otherwise the batched subagents stay. Either way the owner decides, and no published score changes.
- **After this run, not before:** re-set the size bins on the human data, and decide on harder factors.

### Changes since 15 November

All made on 17 December 2026, before any human data existed. The plan above already includes them.

1. **The model panel is now the pooled standard, not the original November panel.** The benchmark moved to two pooled persona panels per round on 28 November, and the pilot was judged again that way (METHODS items 21 and 22); comparing people with a panel the benchmark no longer uses would test the wrong thing. `compare_panels.py`'s default changed accordingly; `--model-run main` gives the old comparison.
2. **The delivery comparison was added.** The API delivery check (12 December, METHODS item 26) found that judging one scenario per call changes every model's gaps. The calibration delivery check (METHODS item 27) found that on public human data this helps only for a contrast between different stories, not on near-minimal pairs. The survey is the first test on the benchmark's own pairs, and the model answers for both deliveries already exist.
3. **The bar check is now printed by the script.** The bar itself is unchanged and still unconfirmed.
4. **Recruiting and costs were added** (the sections above).

## Things only you can decide or do

- **Confirm the bar** for using the model panel alone, before the data comes in.
- **Choose how to recruit and how many people.** For a paid panel, also say whether you have an academic account, and I'll build the code form and the completion step.
- **Ethics.** The survey collects no identifying information, is voluntary, is limited to adults, warns about content and explains itself at the end. Whether that is enough depends on where you work and who you recruit. If your institution requires review for surveys of people, get it before recruiting.

## Known limits of this survey

- Nothing stops one person taking it twice; each attempt gets a new random code.
- The page's source contains both versions of every scenario. A participant who goes looking can find them.
- People judge 30 scenarios in one sitting, several on the same theme, as the batched model judges did. This is the batched delivery, so the delivery comparison asks which model delivery matches people who also read in a batch.
- On a paid panel, forms are assigned at random unless the page is changed, so versions are only roughly balanced.
- Answers are tied to this exact set of scenarios. If `vignettes.json` changes, rebuild the survey with `python3 pipeline/make_survey.py`; codes from the old survey are then no longer valid for the new one.
