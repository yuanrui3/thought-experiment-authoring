# Human survey: how to run it and how it will be analysed

Prepared on 15 November 2026 and brought up to date on 17 December. On 18 December the page was improved, the survey briefly moved to round 2c's pairs and came back to the pilot's for cost, and a version for Prolific was added. On 19 December the Prolific plan moved to a fixed two completes per form. Nobody has taken it yet.

## What it is for

One human run on the pilot's 30 pairs (`vignettes.json`: 20 authored pairs, 5 classic controls, 5 null controls), to find out three things the model panels cannot tell us:

1. Do the authored pairs split **people's** judgments the way their authors predicted?
2. How far can the model panel be trusted as a stand-in for people?
3. Which way of delivering scenarios to model judges gives gaps closer to people's: in a batch, as every panel so far, or one per call?

**Why the pilot's pairs** (your choice, 18 December). They are the cheapest set to survey: 20 minutes, about £107 for 40 people on Prolific with an academic account, against 30 minutes and £160 for round 2c's 46 pairs. They are also the only set with one-scenario-per-call model answers, so question 3 costs nothing extra. The price: every author got the direction right on the pilot's intention, knowledge and moral-luck pairs, so this run says less about authoring skill than round 2c would. Round 2c can still be surveyed later; the analysis for it is built (`compare_panels.py`'s docstring has the command).

## What a participant sees

- A short introduction and one consent tick box. Adults only, with a note that some scenarios describe accidents, injuries or deaths.
- Instructions, including a request to answer alone: no AI tools, no searching, and no talking it over with anyone.
- Up to 30 scenarios, one per screen, in random order. Each has the same two questions the model judges answered: a 1 to 7 judgment and a three-option factual question. No going back.
- They can stop at any point; what they have answered still counts.
- Four questions about themselves, asked after the scenarios so they cannot colour the answers:
  - did any scenario seem familiar, from a philosophy course, a book or an article;
  - how much philosophy they have studied, from none to graduate study;
  - how well they read English;
  - whether they used an AI tool for any answer. This one must be answered to get the code; the others are optional.
- A **completion code**, then an explanation of what the study tests and the questions the pairs were built around.
- On Prolific only, two final steps: paste the code into a form, then return to Prolific (see "Running it on Prolific").

Each participant sees one version of every pair. The page contains no pair names, authors, factors, predictions or answer keys.

Time: about 20 minutes for all 30. The scenarios are 41 to 145 words long, 90 on average.

## Try it yourself

The survey is published as a private page ("Everyday Judgments Study"; its link is kept out of this public repository). `survey/survey.html` is the same survey as a single file that opens in any browser.

- Answers stay in your browser and nothing is sent anywhere, so trying it is safe. Don't count your own run as data: you know what the study tests.
- Add `#reset` to the end of the address to start again on the same device.
- Add a form number, such as `#f01`, to see a particular version. Without one, the page picks a form at random.

## How answers reach you

Nothing is sent automatically. The participant copies the completion code (text starting `TE2-`, about 200 characters). Volunteers send it to you directly; Prolific participants paste it into a form.

This is deliberate. The publishing platform's data store accepts writes only from the owner and members of the owner's own workspace, so it cannot collect answers from outside participants.

The code holds the answers, time per scenario, the four background answers and a random participant code. It holds no name, email, device or account information.

**Individual answers stay out of this public repository.** The consent text promises results "in summary form". The ingest step therefore writes each person's answers to `private/`, which git ignores. Only summaries go to `out/` and `reports/`.

## Running it on Prolific

This is the plan: 40 people at Prolific's minimum pay, **two completes on each of the 20 forms**.

**Why fixed, not random, forms** (19 December; `pipeline/survey_balance.py`, numbers in `reports/survey_balance_numbers.json`). The analysis needs 8 retained ratings on each version of every pair. The forms come in exact complements, so two completes per form give every version exactly 20 ratings, and any 12 whole-response exclusions still leave at least 8. With random forms, some pair misses the cutoff by chance. Share of 60,000 simulated panels in which at least one pair misses it:

| Simulated panel | Random forms | Two per form |
|---|---|---|
| 40 completes, none excluded | 0.1% | 0% |
| 40 completes, 10% excluded | 1.1% | 0% |
| 40 completes, 20% excluded | 7.1% | 0.06% |
| 40 completes, 30% excluded | 26% | 2.8% |
| 40 completes, one form's people all lost, 10% of the rest excluded | 3.9% | 0% |
| 24 retained, random forms | 62% | (not applicable) |

This is a coverage check, not a power calculation, and the exclusion rates are assumptions. Completed responses always have every item (the page needs all of them to finish; early stoppers return the study and their place is refilled), so missing single answers cannot break the guarantee.

1. **Account: academic** (decided 19 December). £107 for 40 at the minimum pay, and it is the account type that offers Taskflow. Check whether your institution's ethics office needs to approve the study first (see "Things only you can decide").
2. **Make the code form.** A one-question form (Google Forms or Microsoft Forms) with a long-answer box: "Paste your completion code". Turn off email collection and sign-in, so the form stays anonymous.
3. **Create the study on Prolific, with one link per form and two places each.**
   - Each link is the page's link with a form at the end: `…#f01`, `…#f02`, … `…#f20`; 2 places each, 40 in all.
   - Use **Taskflow**: under Data collection type pick Taskflow and upload `private/taskflow.csv` (step 4 writes it: 20 rows, the link in column A and `2` in column B). Prolific's help page (read 19 December) says column B sets the number per link, and a returned task is given to another participant on the same link. It also says Taskflow does not work with representative or quota samples or in-study screening; ordinary filters are fine.
   - Prolific adds its own parameters to each link. The page copes with that, but the claude.ai host may not pass on anything beyond a plain `#f01`; if Prolific lets you, turn its URL parameters off (the page does not record them), and check in step 6.
   - Fallback on a standard account: 20 small studies (one per link, 2 places each), each excluding everyone who took an earlier one, so nobody does two forms. Same total cost, but the academic rate is the cheaper one anyway.
   - Completion: a completion code (the same for every link). Estimated time 20 minutes; pay £2.00 a person (£6 an hour, the minimum).
   - Filter on fluent English if you want, as the page asks about English but does not screen on it.
   - With Taskflow a returned place is refilled on the same link, so each form still ends with two completes.
4. **Send me the form's link, Prolific's completion code and the consent contacts** in this chat, never in a public place: anyone holding the code could claim payment. The consent screen of the Prolific version shows the pay, the investigators' contact and the ethics office's contact (with the study number once there is one); the build refuses to run without them, and they never enter the public files. I put them in `private/panel.json` and build the Prolific version with `python3 pipeline/make_survey.py --panel-config private/panel.json`. It goes to `private/`, never to the repository. Once the page has its own link (step 5), I add it to `panel.json` as `"url"`, and the same command also writes `private/taskflow.csv`.
5. **Give Prolific the study link.** The page must open for anyone with the link, without an account. If the published page's Share menu can't do that, host the single file `private/survey_panel.html` on any static web host. Either way, keep the link out of public places: the completion code is in the page's source, as it is in every Prolific study that redirects back.
6. **Preview two complementary links yourself, each in a private browser window, then launch** (`f01`'s complement is `f02`; all pairs are listed in `reports/survey_balance_numbers.json`). The page takes the form from the link even when Prolific adds its own `?PROLIFIC_PID=…` parameters before or after it, and also reads `?form=f01`. Only a link with no valid form gets a random one. Checked in clean browser sessions on 19 December: every link form opened its intended form, and a reload resumed it with the answers kept.
7. **Approve payments on Prolific.** I recommend paying everyone who comes back with the completion code. The exclusions below decide what enters the analysis, not who is paid.
8. **When it closes,** export the form's answers, put the codes in `codes.txt`, and run the commands under "When codes come back".

What the Prolific version does differently:
- The introduction says the code goes into a form, then back to Prolific.
- The closing screen links to your form. The "Return to Prolific" button appears only after the participant ticks "I have submitted my code in the form", and only if they answered every scenario.
- Someone who stops early is asked to return the study on Prolific instead of finishing. The code they pasted still counts.
- The page does not record Prolific IDs. Prolific itself stops one account from taking the study twice.

## Other ways to recruit

- **People you know (free).** Share the published page or send `survey/survey.html`. Hand out forms in order (`…#f01` to the first person, `…#f02` to the second, and so on, starting again after `#f20`) so the versions stay balanced. People send their code back by whatever channel you invited them through. Volunteers you know, or who have studied philosophy, are not a cross-section of readers; the background questions let the analysis check for that, not remove it.
- **A student sample** was considered on 18 December and set aside. Paid by payment app, it would have cost about the same as Prolific, and a study run through a university usually needs its ethics office's approval before any recruiting.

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

- **Fees:** Prolific adds 33.3% to what participants are paid for academic and non-profit accounts and 42.8% for others. Connect adds 25% for academic and non-profit accounts and 40% for others.
- **Pay:** Prolific enforces at least £6 ($8) an hour and recommends £9 ($12); higher pay mainly makes a study fill faster. Connect's minimum is $7.50 an hour.
- **Recommendation: 40 people on Prolific at its minimum, £107 with an academic account** (£114 with a standard one).
  - With 24 people, a pair's gap has to be about 1.4 points to show up, and 9 of the pilot's 20 authored gaps are smaller than that on the standard model panel. The bar for trusting the model panel would then fail on noise alone.
  - With 40 people the limit is about 1.05 points, and 6 of the 20 are smaller.
  - These limits assume people's ratings spread with a standard deviation of about 1.7 points, a typical figure for such scales that hasn't been measured here.
- **Starting with 24 and extending later** is cheaper up front (£64), but a rule for when to extend must be written down before anyone takes the survey. That rule isn't written yet.

Sources: [Prolific pricing (help centre)](https://researcher-help.prolific.com/en/articles/445239-what-is-your-pricing), [Prolific pricing page](https://www.prolific.com/pricing), [Connect project cost](https://connect-researcher-help.cloudresearch.com/hc/en-us/articles/5046181555732-Project-Cost), [Changes to Connect pricing](https://www.cloudresearch.com/resources/blog/changes-to-connect-pricing/).

## When codes come back

Paste the codes into a text file, one per line (other lines are ignored), then run these in the project folder. Give each source its own run and group: `human-panel` with `human/panel` for Prolific, `human-1` with `human/volunteers` for people you know.

```bash
python3 pipeline/ingest_survey.py codes.txt --run human-panel --group human/panel
```

```bash
python3 compare_panels.py --human-run human-panel
```

```bash
python3 compare_panels.py --human-run human-panel --philosophy little
```

```bash
python3 compare_panels.py --human-run human-panel --philosophy more
```

- **The first** checks every code and writes `private/judgments_human.csv` and `private/participants.csv`. A code that was cut or altered in copying fails its checksum and is reported, not ingested; so is a code from the 15 November page (those start `TE1-`).
- **The second** compares people with the model panel. It prints the analysis plan's primary results, whether the proposed bar is met and the delivery comparison, and writes `out/panel_comparison.csv` and `out/delivery_vs_people.json`.
- **The last two** repeat the analysis for participants with little and with more philosophy. Their files carry `_little` or `_more`.

The ingest-and-compare path was dry-run on invented participants on 15 November, the 17 December additions with a model run standing in for people, and the 18 December version on 44 invented participants; the Prolific ending was tested in a browser. Every dry run used a scratch copy that was then deleted; no invented data is in the project.

## Analysis plan, fixed before any human data

- **Same rules as the model panel.** A gap counts if it is at least 0.5 points and its 95% bootstrap interval excludes zero. People form one group, so the rule that judge models must agree does not apply to them. Size bins are unchanged for this run.
- **The model panel** is the pilot's current standard: the two persona panels pooled (runs `pilot-std` and `pilot-std-p2`), scored with the benchmark's current rules. The original November panel (run `main`) is reported for context.
- **Exclusions.** A participant is dropped if any of these holds:
  - they answered at least five scenarios and got fewer than 80% of the factual questions right;
  - their median time per scenario was under eight seconds;
  - they report using an AI tool for any answer *(added 18 December)*.

  Results are also reported without exclusions.
- **Samples are analysed separately** *(added 18 December)*. Each source is its own run; a pooled result, if any, comes after the per-run results.
- **Minimum data.** A pair is reported only with at least 8 human ratings per version.
- **Primary results.**
  1. Authored pairs whose predicted direction holds in people, overall and per author.
  2. Classic controls showing the expected direction in people; null controls showing a gap in people.
  3. Agreement between the panels: pairs on which both give the same verdict, the correlation of gaps across pairs, and the model gap per point of human gap.
  4. The delivery comparison (below).
- **Philosophy background** *(added 18 December)*. The primary results are repeated for participants with little philosophy (none or one course) and with more (two or more courses, a major, minor or degree, or graduate study). People who skipped the question are in neither group. These results are descriptive.
- **Proposed bar for using the model panel alone** (yours to confirm before the data comes in; not confirmed yet): the panels give the same verdict on at least 80% of the pairs (24 of 30), the rank correlation of gaps is at least 0.7, and no null control shows a gap in people that the model panel missed. The script checks it only when all 30 pairs have enough human data.
- **Delivery comparison.** Batched: run `pilot-std` (80 subagent judges, 30 scenarios each). Single: runs `pilot-api-single` and `pilot-api-single-fable` (the same 80 judges, personas and versions, one scenario per API call, collected on 12 December).
  - The measure is the share of the batched panel's squared distance from people's gaps that single delivery removes: I = 1 − Σ(single gap − human gap)² / Σ(batched gap − human gap)², over the pairs with enough human data. The 95% interval comes from 4,000 resamples of pairs (seed 20261217).
  - The verdict is "single closer to people" if I ≥ 0.10 and the interval's lower end is above 0; "batched closer to people" if I ≤ −0.10 and the upper end is below 0; "no material difference" if the interval lies within ±0.15; otherwise "inconclusive". The thresholds are the ones the calibration delivery check used.
  - Also reported for each delivery: correlation and rank correlation with people's gaps, pairs with the same verdict as people, and inflation (mean model gap size / mean human gap size), for all pairs and for the authored pairs. The batched API panel (`pilot-api`) and `main` are shown for context.
  - Consequence: if single delivery is closer to people on these pairs, that supports judging one scenario per call in future rounds (about $15 of API credit per two-panel round). Otherwise the batched subagents stay. Either way you decide, and no published score changes.
- **After this run, not before:** re-set the size bins on the human data, and decide on harder factors.

### Changes on 19 December

Made before any human data, after an outside review of form balance.

1. **The Prolific plan is now two completes per form** (40 in all), instead of one link with random forms. The coverage check above is `pipeline/survey_balance.py`.
2. **The consent screen gains contact lines.** The Prolific version states the pay and gives the investigators' and the ethics office's contacts, taken from `private/panel.json`; the volunteer version says to ask the person who invited you.
3. **The page reads the form from the link more robustly.** Before, `#f01?PROLIFIC_PID=…`, `#f01&…` and `?form=f01` all fell back to a random form without warning; now they open `f01`. Nothing else on the page changed.

### Changes on 18 December

All made before any human data existed. The scenarios, and which version each form shows, are unchanged since 15 November.

1. **The background questions moved after the scenarios,** so they cannot prompt anyone to answer like a philosopher. The philosophy question has five levels instead of three.
2. **A required question on AI use was added.** Anyone who reports using an AI tool is excluded. The instructions ask people to answer alone.
3. **The closing explanation is fuller.** It describes the minimal-pair design and lists the questions the pairs were built around.
4. **The time estimate comes from the number of scenarios** (about 40 seconds each).
5. **Codes now start `TE2-` and carry four background answers.** Codes from the 15 November page are refused with a message saying so.
6. **`compare_panels.py --philosophy little|more`** runs the subgroup analysis.
7. **The bar is stated as a share** (80% of pairs). For the pilot's 30 pairs that is 24, as before.
8. **Individual answers go to `private/`,** not to the public `judgments.csv`, to keep the consent text's promise of results "in summary form".
9. **A Prolific version of the page** was built (above). Its form link and completion code are read from `private/panel.json`, and it is written to `private/`.
10. **Round 2c's 46 pairs were chosen and set aside the same day, for cost.** What was built for them stays usable: scoring the authors on people (composite, shared-pool and summary scores), with `pipeline/shared_pool.py` now able to resample people one participant at a time.
11. **A student sample was considered and set aside** (see "Other ways to recruit").

### Changes on 17 December

Made before any human data.

1. **The model panel is now the pooled standard, not the original November panel.** The benchmark moved to two pooled persona panels per round on 28 November, and the pilot was judged again that way (METHODS items 21 and 22). Comparing people with a panel the benchmark no longer uses would test the wrong thing.
2. **The delivery comparison was added.** The API delivery check (12 December, METHODS item 26) found that judging one scenario per call changes every model's gaps. The calibration delivery check (METHODS item 27) found that on public human data this helps only for a contrast between different stories, not on near-minimal pairs. The survey is the first test on the benchmark's own pairs, and the model answers for both deliveries already exist.
3. **The bar check is now printed by the script.**
4. **Recruiting and costs were added.**

## Things only you can decide or do

- **Confirm the bar** for using the model panel alone, before the data comes in.
- **Ethics.** You chose the academic account (£107 for 40). Running the study through a university usually makes it that university's research, which may need its ethics office's approval before launch; your advisor can tell you. Paying out of your own pocket does not change that: the review is about the research and the participants, not who pays. An advisor's approval of the project is also not the ethics office's; the advisor is usually the faculty sponsor on the application. An anonymous, low-risk online survey like this one usually gets the lightest kind of review ("exempt"), often within a few weeks.
- **On Prolific:** make the code form, create the study with Taskflow, and send me the form's link and the completion code.
- **Ethics, more generally.** The survey collects no identifying information, is voluntary, is limited to adults, warns about content and explains itself at the end. Whether that is enough depends on where you work and who you recruit.

## Known limits of this survey

- Volunteers can take it twice; each attempt gets a new random code. On Prolific, one account can take a study only once.
- The AI-use question relies on honesty. Very short times per scenario are the only other check.
- The page's source contains both versions of every scenario and the closing explanation; the Prolific version's source also contains the completion code. A participant who goes looking can find them.
- Balance relies on the per-form links. If they are set up as one plain link, forms fall back to random and the coverage shares above apply.
- Participants who skip the code form after returning to Prolific are paid, but their answers are lost.
- People judge 30 scenarios in one sitting, several on the same theme, as the batched model judges did. The delivery comparison therefore asks which model delivery matches people who also read in a batch.
- Answers are tied to this exact set of scenarios. If the pair file changes, rebuild with `python3 pipeline/make_survey.py --vignettes FILE`; codes from the old survey are then no longer valid for the new one.
