# Human survey: how to run it and how it will be analysed

Prepared on 15 November 2026. Brought up to date on 17 December. On 18 December it was adapted so it also suits a student sample, and switched to round 2c's pairs. Nobody has taken it yet.

## What it is for

People judge round 2c's 46 pairs (`round2/vignettes_c.json`):

- 36 authored pairs, nine each from Haiku, Sonnet, Opus and Fable, on the three contested factors (avoidable vs. unavoidable harm, knowing the rule in causal judgment, moral luck in wrongness);
- 5 classic controls and 5 null controls.

The survey answers three questions the model panels cannot:

1. Do the authored pairs split **people's** judgments the way their authors predicted?
2. Does the author ranking hold when people are the readers? On the pooled model panel, round 2c's summary scores are Opus 77.0, Fable 73.6, Sonnet 70.0 and Haiku 63.8.
3. How far can the model panel be trusted as a stand-in for people?

**Why round 2c, not the pilot's 30 pairs** (your choice, 18 December). Every author got the direction right on the pilot's intention, knowledge and moral-luck pairs, so those pairs barely test authoring, and round 2 replaced them. Round 2c is the latest round with all four authors and the pooled two-panel standard, so it is where the benchmark's results are. The switch has two costs:

- The delivery comparison planned on 17 December can't run. No one-scenario-per-call answers exist for round 2c, and collecting them would cost about $11 of API credit, more than the $1.48 left.
- The survey takes about 30 minutes instead of 20.

## What a participant sees

- A short introduction and one consent tick box. Adults only, with a note that some scenarios describe accidents, injuries or deaths.
- Instructions, including a request to answer alone: no AI tools, no searching, and no talking it over with anyone.
- Up to 46 scenarios, one per screen, in random order. Each has the same two questions the model judges answered: a 1 to 7 judgment and a three-option factual question. No going back.
- They can stop at any point; what they have answered still counts.
- Four questions about themselves, asked after the scenarios so they cannot colour the answers:
  - did any scenario seem familiar, from a philosophy course, a book or an article;
  - how much philosophy they have studied, from none to graduate study;
  - how well they read English;
  - whether they used an AI tool for any answer. This one must be answered to get the code; the others are optional.
- A **completion code**. Then an explanation of what the study tests and the questions the pairs were built around, taken from the factor list in the pair file. Readers interested in philosophy and AI get the substance at the end, once their answers are fixed.

Each participant sees one version of every pair. The page contains no pair names, authors, factors, predictions or answer keys.

Time: about 30 minutes for all 46. The scenarios are 61 to 141 words long, 98 on average. People read all 46 in one sitting, as round 2c's model judges did.

## Try it yourself

The survey is published as a private page ("Everyday Judgments Study"; its link is kept out of this public repository). `survey/survey.html` is the same survey as a single file that opens in any browser.

- Answers stay in your browser and nothing is sent anywhere, so trying it is safe. Don't count your own run as data: you know what the study tests.
- Add `#reset` to the end of the address to start again on the same device.
- Add a form number, such as `#f01`, to see a particular version. Without one, the page picks a form at random.

## How answers reach you

Nothing is sent automatically. The participant copies the completion code (text starting `TE2-`, about 300 characters) and sends it to you.

This is deliberate. The publishing platform's data store accepts writes only from the owner and members of the owner's own workspace, so it cannot collect answers from outside volunteers. The code works for anyone who can open the page.

The code holds the answers, time per scenario, the four background answers and a random participant code. It holds no name, email, device or account information. The channel a code arrives by can tell you who sent it, so keep the codes in a file without names if you want the answers unlinked from people.

**Individual answers stay out of this public repository.** The consent text promises results "in summary form". The ingest step therefore writes each person's answers to `private/`, which git ignores. Only summaries go to `out/` and `reports/`.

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

Set the study's time to 30 minutes and the pay at or above the platform's minimum. Restrict it to fluent English readers if the platform allows.

### Option 3: students interested in philosophy and AI

Added 18 December. Students like these are engaged and easy to reach. But they are not the readers the benchmark is about.

- **What it measures.** The benchmark asks authors to predict how ordinary adult readers judge their pairs. Students drawn to philosophy have often met the textbook versions of these questions, and that may change how they judge them. A student run therefore answers a narrower question: do the pairs split *these* readers the way the authors predicted? The analysis reports participants with little and with more philosophy separately. With 40 people that split is descriptive.
- **What stays the same.** The scenarios are unchanged. The model ratings are tied to their exact wording, so rewriting them for a more sophisticated reader would break the comparison with the model panels.
- **Cost.** Prolific's floor for a 30-minute study is about $5.33 a person ($8 an hour plus the 33.3% academic fee), or $213 for 40 people. Students paid $5 each through a payment app come to $200 for 40, about the same.
- **How to run it.**
  1. Hand out forms in order (`#f01`, `#f02`, …) as in option 1, so the versions stay balanced. Keep a note of which numbers you have sent.
  2. Recruit beyond a single philosophy club if you can. The less philosophy the sample has studied, the closer it is to the benchmark's readers.
  3. Set a closing date and ask people not to discuss the scenarios until then. Friends who compare notes see both versions of a pair.
  4. Pay once per person, and never depending on the answers. Decide in advance whether people who stop early are paid, and say so in the invitation.
  5. Ingest them as their own run (`--run human-students --group human/students`; see "When codes come back").
- **Paying through a payment app** (such as Venmo or Zelle; checked 18 December 2026):
  - People send their code and their payment handle. Copy the code into `codes.txt`; keep the handles in a separate file, outside this project or in `private/`, and delete them once everyone is paid. The page itself stays anonymous, but you, as the payer, can tell who sent which code. The invitation says so.
  - Mark each payment private and use a neutral note such as "thanks". Older Venmo accounts can still default to public payments.
  - Send from a bank account or balance: both apps charge nothing for that. Venmo charges 3% to pay from a credit card.
  - Both apps' terms bar personal accounts from business or commercial payments ([Venmo user agreement](https://venmo.com/legal/us-user-agreement), [Zelle service agreement](https://www.zellepay.com/legal/user-service-agreement)). Small payments to participants are a grey area, not clearly allowed. A university may also have its own rules for paying participants.
  - One payment per sender also stops repeat attempts.
- **Invitation.** It says what the study is part of without saying what it tests:

  > I'm running a short study for a project on evaluating AI systems. You read 46 short scenarios and give your judgment on each; it takes about 30 minutes. There are no right answers, and the survey page collects no name or email. At the end you get a completion code and an explanation of what the study tests and the philosophical questions behind it. To be paid, send me the code with your Venmo or Zelle handle; I keep handles apart from answers and delete them once everyone is paid. [How much you pay, and whether people who stop early are paid.] Please do it on your own, without AI tools, and don't discuss the scenarios with anyone until [closing date].

- **Ethics, before any recruiting.** At many universities, research with people run by a student or employee needs the ethics office's (IRB's) approval or exemption ruling *before any recruiting*, including social-media posts and the invitation text. A student usually cannot be the study's lead (principal investigator), so a faculty member has to be. Newsletters and participant pools usually ask for that approval too. Ask the IRB office first, and say whether the work is part of your university role.

## How many people, and what it costs

| Complete responses | Ratings per version of each pair | What it supports |
|---|---|---|
| 16 | 8 | The minimum the analysis accepts; direction only, wide intervals |
| 24 | 12 | Whether model gaps line up with people's overall; most single-pair verdicts stay unclear |
| 40 | 20 | The same depth as round 2c's pooled model panel (20 ratings per model and version); the smallest run that can test the panel pair by pair |
| 80 | 40 | The target named in the methods note |

These figures assume balanced forms. People who stop early count for the scenarios they answered.

**Cost for the 30-minute survey on a paid panel** (fees and minimums checked on 17 December 2026; check the platform's own calculator, including any VAT, before paying). For a student sample, see option 3.

| People | Prolific at its minimum, £6/h: academic / standard fee | Prolific at its recommended £9/h, academic fee | Connect at its minimum, $7.50/h: academic / standard fee |
|---|---|---|---|
| 24 | £96 / £103 | £144 | $112 / $126 |
| 40 | **£160** / £171 | £240 | $188 / $210 |
| 80 | £320 / £343 | £480 | $375 / $420 |

- **Fees:** Prolific adds 33.3% to what participants are paid for academic and non-profit accounts and 42.8% for others. Connect adds 25% for academic and non-profit accounts and 40% for others. Connect has offered fee-free trials to new accounts, but its pages give conflicting terms.
- **Pay:** Prolific enforces at least £6 ($8) an hour and recommends £9 ($12); higher pay mainly makes a study fill faster. Connect's minimum is $7.50 an hour.
- **Recommendation: 40 people**, from whichever source you use.
  - With 24 people, a pair's gap has to be about 1.4 points to show up, and 13 of round 2c's 36 authored gaps are smaller than that on the pooled model panel. The bar for trusting the model panel would then fail on noise alone.
  - With 40 people the limit is about 1.05 points, and 9 of the 36 are smaller.
  - These limits assume people's ratings spread with a standard deviation of about 1.7 points, a typical figure for such scales that hasn't been measured here.
- **Starting with 24 and extending later** is cheaper up front, but a rule for when to extend must be written down before anyone takes the survey. That rule isn't written yet.

Sources: [Prolific pricing (help centre)](https://researcher-help.prolific.com/en/articles/445239-what-is-your-pricing), [Prolific pricing page](https://www.prolific.com/pricing), [Connect project cost](https://connect-researcher-help.cloudresearch.com/hc/en-us/articles/5046181555732-Project-Cost), [Changes to Connect pricing](https://www.cloudresearch.com/resources/blog/changes-to-connect-pricing/), [Connect offer for new researchers](https://cloudresearch.com/connect-offer-researchers).

## When codes come back

Paste the codes into a text file, one per line (other lines are ignored), then run these in the project folder. Give each source its own run and group: for example `human-students` with `human/students`, or `human-panel` with `human/panel`.

```bash
python3 pipeline/ingest_survey.py codes.txt --run human-students --group human/students
```

```bash
python3 compare_panels.py --human-run human-students
```

```bash
python3 compare_panels.py --human-run human-students --philosophy little
```

```bash
python3 compare_panels.py --human-run human-students --philosophy more
```

- **The first** checks every code and writes `private/judgments_human.csv` and `private/participants.csv`. A code that was cut or altered in copying fails its checksum and is reported, not ingested; so is a code from the earlier, pilot-pair pages (those start `TE1-`).
- **The second** compares people with the model panel and scores the authors on people. It prints the analysis plan's primary results and whether the proposed bar is met, and writes `out/panel_comparison.csv`, `out/delivery_vs_people.json` (each model panel against people) and `out/author_scores_people.json`. It takes about half a minute.
- **The last two** repeat the analysis for participants with little and with more philosophy. Their files carry `_little` or `_more`.

The ingest-and-compare path was dry-run on invented participants on 15 November, and the 17 December additions with a model run standing in for people. The round 2c survey of 18 December was tested in a browser and dry-run on 44 invented participants. Every dry run used a scratch copy that was then deleted; no invented data is in the project.

## Analysis plan, fixed before any human data

- **Same rules as the model panel.** A gap counts if it is at least 0.5 points and its 95% bootstrap interval excludes zero. People form one group, so the rule that judge models must agree does not apply to them. Size bins are unchanged for this run.
- **The model panel** is round 2c's pooled standard (runs `round2c` and `round2c-p2`, 20 ratings per model and version), scored with the benchmark's current rules. Its published author scores are in `reports/summary_round2c_pooled_numbers.json`. Each panel alone is shown for context.
- **Exclusions.** A participant is dropped if any of these holds:
  - they answered at least five scenarios and got fewer than 80% of the factual questions right;
  - their median time per scenario was under eight seconds;
  - they report using an AI tool for any answer.

  Results are also reported without exclusions.
- **Samples are analysed separately.** Each source (volunteers, a paid panel, students) is its own run. Results are reported per run; a pooled result, if any, comes after the per-run results.
- **Minimum data.** A pair is reported only with at least 8 human ratings per version.
- **Primary results.**
  1. Authored pairs whose predicted direction holds in people, overall and per author.
  2. Classic controls showing the expected direction in people; null controls showing a gap in people.
  3. Agreement between the panels: pairs on which both give the same verdict, the correlation of gaps across pairs, and the model gap per point of human gap.
  4. **Authors scored on people,** with the benchmark's own scoring code, beside the pooled model panel's published numbers:
     - the composite, from `score.py` on the kept participants, with the round's audits;
     - the shared-pool score, with people's gaps as the target. Its spread comes from 2,000 resamples of whole participants;
     - the summary, 0.5 × composite + 0.5 × shared-pool score;
     - the order of authors by summary, for people and for the model panel.

     This needs every item rated at least 8 times per version. It is descriptive: with nine pairs per author, an order that changes within the resampling spread is not evidence of a different order.
- **Philosophy background.** The primary results are repeated for participants with little philosophy (none or one course) and with more (two or more courses, a major, minor or degree, or graduate study). People who skipped the question are in neither group. These subgroup results are descriptive.
- **Proposed bar for using the model panel alone** (yours to confirm before the data comes in; not confirmed yet):
  - the panels give the same verdict on at least 80% of the pairs (37 of 46);
  - the rank correlation of gaps is at least 0.7;
  - no null control shows a gap in people that the model panel missed.

  The script checks it only when all 46 pairs have enough human data. A pass on a student sample is reported as a result for that sample; it does not confirm the bar for the general readers the benchmark is about.
- **Delivery comparison:** not run on round 2c (see "What it is for"). The code stays, for the pilot's set (`compare_panels.py`'s docstring has the command).
- **After this run, not before:** re-set the size bins on the human data.

### Changes on 18 December

All made before any human data existed.

**So the survey also suits students interested in philosophy and AI.** The scenarios, and which version each form shows, were not changed.

1. **The background questions moved after the scenarios.** Asking about philosophy first could prompt people to answer like philosophers. The philosophy question now has five levels instead of three.
2. **A question on AI use was added, and it is required.** Anyone who reports using an AI tool is excluded. The instructions ask people to answer alone, without AI tools or searching.
3. **The closing explanation is fuller.** It describes the minimal-pair design and lists the questions the pairs were built around.
4. **The time estimate comes from the number of scenarios** (about 40 seconds each).
5. **Codes now start `TE2-` and carry four background answers.** Codes from earlier pages are refused with a message saying so.
6. **`compare_panels.py --philosophy little|more`** runs the subgroup analysis.
7. **Option 3 (a student sample)** was added under Recruiting.

**Then, at your choice, the survey moved to round 2c's 46 pairs.**

8. **The survey is built from `round2/vignettes_c.json`** (`pipeline/make_survey.py --vignettes`; the manifest records the file, and ingesting reads it from there). There are 20 forms as before, now with 46 scenarios each.
9. **The model panel is round 2c's pooled standard**, and the authors are scored on people (primary result 4). `pipeline/shared_pool.py` gained a `--judgments` option and resamples people one participant at a time; its round 2c model numbers were re-run and reproduce exactly.
10. **The bar is stated as a share** (80% of pairs: 24 of 30 before, 37 of 46 now). The other two conditions are unchanged.
11. **The delivery comparison runs only when one-scenario-per-call answers exist**, which they don't for round 2c.
12. **Individual answers go to `private/`,** not to the public `judgments.csv`, to keep the consent text's promise of results "in summary form".

### Changes on 17 December (for the pilot's set)

Made before any human data. Most were superseded by the switch to round 2c on 18 December.

1. **People were to be compared with the pilot's pooled standard panel** (runs `pilot-std` and `pilot-std-p2`), the benchmark's panel since 28 November (METHODS items 21 and 22), instead of the original November panel.
2. **A delivery comparison was added:** batched judging against one scenario per call, each measured against people's gaps (METHODS items 26 and 27). It needs one-scenario-per-call answers, which exist only for the pilot's pairs.
3. **The bar check was added to the script.**
4. **Recruiting and costs were added.**

## Things only you can decide or do

- **Confirm the bar** for using the model panel alone, before the data comes in.
- **Choose how to recruit and how many people.** For a student sample, also decide:
  - the pay per person, and whether people who stop early are paid;
  - the closing date;
  - and check with the university's IRB office.

  For a paid panel, say whether you have an academic account, and I'll build the code form and the completion step.
- **Ethics.** The survey collects no identifying information, is voluntary, is limited to adults, warns about content and explains itself at the end. Whether that is enough depends on where you work and who you recruit. If your institution requires review for surveys of people, get it before recruiting.

## Known limits of this survey

- Nothing stops one person taking it twice; each attempt gets a new random code. Paying once per person helps.
- The AI-use question relies on honesty. Very short times per scenario are the only other check.
- A student sample, however careful, is not a cross-section of readers, and the philosophy question shows only one way in which it differs.
- 46 scenarios is a long sitting. Each person gets their own random order, so fatigue spreads evenly across pairs instead of hitting the same ones.
- The page's source contains both versions of every scenario, and the closing explanation. A participant who goes looking can find them.
- On a paid panel, forms are assigned at random unless the page is changed, so versions are only roughly balanced.
- Answers are tied to this exact set of scenarios. If the pair file changes, rebuild with `python3 pipeline/make_survey.py --vignettes FILE`; codes from the old survey are then no longer valid for the new one.
