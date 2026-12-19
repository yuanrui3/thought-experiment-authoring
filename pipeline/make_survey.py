#!/usr/bin/env python3
"""Build the human survey (protocol survey-v2, 18 December 2026) from a pair file: the pilot's by default.

Paid-panel build: python3 pipeline/make_survey.py --panel-config private/panel.json
  panel.json = {"form": "<URL of the form people paste their code into>", "cc": "<Prolific completion code>",
                "pay": "<e.g. £2.00>", "researcher": "<investigators' names and contact email>",
                "ethics": "<the ethics office's name, contact and study number>",
                "url": "<optional: the hosted panel page's link, without a #form>"}.
  pay, researcher and ethics are shown on the consent screen; they stay out of the public build.
  Writes private/survey_panel.html and private/survey_panel_page.html (git ignores private/), because a completion
  code in the public repository would let anyone claim payment. The public survey/ files stay the volunteer version.
  With "url", also writes private/taskflow.csv for Prolific's Taskflow: one row per form, link#fNN and 2 places.


Writes:
  survey/survey.html            standalone page (send the file, or host it anywhere)
  survey/survey_page.html       the same page as a fragment, for publishing as an Artifact
  pipeline/survey_manifest.json private key: item code -> pair and version, and the forms

The page shows each participant ONE version of every pair, in random order, with
no pair ids, authors, factors, predictions or answer keys anywhere in it. Answers
never leave the browser by themselves: at the end the participant gets a completion
code to send back, which pipeline/ingest_survey.py turns into judgments.csv rows.
"""
import json, os, random, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"   # no i, l, o, 0, 1: safe to read aloud and retype

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=20261115)
ap.add_argument("--form-pairs", type=int, default=10, help="number of complementary form pairs")
ap.add_argument("--vignettes", default="vignettes.json", help="pair file, relative to the project folder")
ap.add_argument("--panel-config", help="JSON with the paid panel's code form URL and completion code; output goes to private/")
args = ap.parse_args()

doc = json.load(open(os.path.join(ROOT, args.vignettes), encoding="utf-8"))
panel = None
if args.panel_config:
    panel = json.load(open(args.panel_config, encoding="utf-8"))
    need = {"form", "cc", "pay", "researcher", "ethics"}
    assert need <= set(panel) <= need | {"url"} and panel["form"].startswith("https://") and all(panel[k].strip() for k in need), \
        "panel.json needs form (https URL), cc, pay, researcher and ethics, and may have url"
    panel_url = panel.pop("url", "")
    assert not panel_url or (panel_url.startswith("https://") and "#" not in panel_url), "url: https, no #form"
pairs = doc["pairs"]
rng = random.Random(args.seed)

# opaque two-character item codes
codes = set()
while len(codes) < 2 * len(pairs):
    codes.add(rng.choice(ALPHABET) + rng.choice(ALPHABET))
codes = sorted(codes)
rng.shuffle(codes)
items, key = {}, {}
for p in pairs:
    for v in ("A", "B"):
        c = codes.pop()
        key[c] = {"pair_id": p["pair_id"], "version": v}
        items[c] = {"t": p["versions"][v]["text"], "q": p["judgment_question"]["text"],
                    "l1": p["judgment_question"]["label_min"], "l7": p["judgment_question"]["label_max"],
                    "c": p["comprehension_question"]["text"], "o": p["comprehension_question"]["options"]}
code_of = {(k["pair_id"], k["version"]): c for c, k in key.items()}

# forms: each gives one version of every pair; forms come in complementary pairs so that
# handing out f01, f02, f03, ... in turn keeps the two versions of every pair balanced
forms = {}
n = 0
for _ in range(args.form_pairs):
    order = [p["pair_id"] for p in pairs]
    rng.shuffle(order)
    gets_a = set(order[: len(order) // 2])
    for flip in (False, True):
        n += 1
        forms["f%02d" % n] = [code_of[(p["pair_id"], "A" if ((p["pair_id"] in gets_a) != flip) else "B")] for p in pairs]

manifest = {"protocol": "survey-v2", "seed": args.seed, "vignettes": args.vignettes, "items": key, "forms": forms,
            "code_format": "TE2-<participant>-<form>-<background>-<answers>-<check>; background is 4 digits "
                           "(philosophy 0-5, English 0-3, familiar 0-3, AI use 0-3; 0 = not answered); each answer is "
                           "item code (2) + rating (1) + option (1) + seconds in base 36 (2)"}

# the debrief lists the questions the pairs were built around (shown only after the completion code)
used = {p["factor_id"] for p in pairs}
topics = [{"n": f["name"], "d": f["description"]} for f in doc["factors"] if f["factor_id"] in used and f["factor_id"] != "null"]
minutes = max(5, int(round(len(pairs) * 40 / 60 / 5)) * 5)   # about 40 seconds a scenario, as in the pilot's timing
json.dump(manifest, open(os.path.join(HERE, "survey_manifest.json"), "w"), indent=1)

TEMPLATE = open(os.path.join(HERE, "survey_template.html"), encoding="utf-8").read()
page = (TEMPLATE.replace("/*__ITEMS__*/{}", json.dumps(items, ensure_ascii=False))
                .replace("/*__FORMS__*/{}", json.dumps(forms))
                .replace("/*__TOPICS__*/[]", json.dumps(topics, ensure_ascii=False))
                .replace("/*__PANEL__*/null", json.dumps(panel) if panel else "null")
                .replace("__N_ITEMS__", str(len(pairs)))
                .replace("__MINUTES__", str(minutes)))
assert not any(t in page for t in ("__ITEMS__", "__FORMS__", "__TOPICS__", "__N_ITEMS__", "__MINUTES__", "__PANEL__"))
outdir, stem = (os.path.join(ROOT, "private"), "survey_panel") if panel else (os.path.join(ROOT, "survey"), "survey")
os.makedirs(outdir, exist_ok=True)
open(os.path.join(outdir, stem + "_page.html"), "w", encoding="utf-8").write(page)
full = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '</head>\n<body>\n' + page + "\n</body>\n</html>\n")
open(os.path.join(outdir, stem + ".html"), "w", encoding="utf-8").write(full)
if panel and panel_url:
    # Two completed places per form: the forms are exact complements, so every version gets 20 (pipeline/survey_balance.py).
    with open(os.path.join(outdir, "taskflow.csv"), "w", encoding="utf-8") as f:
        f.writelines("%s#%s,2\n" % (panel_url, name) for name in sorted(forms))
    print("taskflow: %d links x 2 places written to private/taskflow.csv" % len(forms))
leak = [w for w in ("pair_id", "au_", "cc_", "nc_", "A_higher", "B_higher", "factor_id", "correct") if w in page]
print("survey%s: %d items, %d forms, %d KB, written to %s | words that would leak the design: %s" % (
    " (paid panel)" if panel else "", len(items), len(forms), len(full) // 1024, os.path.relpath(outdir, ROOT), leak or "none"))
