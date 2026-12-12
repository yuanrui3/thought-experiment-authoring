#!/usr/bin/env python3
"""Calibration delivery check: is a judge that reads one story per call closer to people than one that reads a batch?

    python3 pipeline/calibration/api_delivery_cal.py check   --batches DIR
    python3 pipeline/calibration/api_delivery_cal.py smoke   --batches DIR
    python3 pipeline/calibration/api_delivery_cal.py plan    --batches DIR
    python3 pipeline/calibration/api_delivery_cal.py submit  single|single-nofable|batched --batches DIR
    python3 pipeline/calibration/api_delivery_cal.py collect --batches DIR
    python3 pipeline/calibration/api_delivery_cal.py analyse --moral-evals DIR --moca DIR
    python3 pipeline/calibration/api_delivery_cal.py explore     (exploratory, added after the analysis; see cmd_explore)
    python3 pipeline/calibration/api_delivery_cal.py spend

DIR for --batches is the calibration batch folder rebuilt by build_batches.py (the story texts are not in this
repository). The rebuild must match pipeline/calibration/manifest.json and the texts the November judges read; that
was checked on 12 December 2026 (moral-evals e8e063a, moca 1b61a20: manifest identical, all 40 texts identical).

PRE-REGISTRATION, 12 December 2026. Written and committed before any call of this check.

WHY
  The API delivery check (reports/API delivery check.md, METHODS item 26) found that all four judge models give
  different item gaps when they read one scenario per call instead of 30 in a batch. Every panel in this benchmark is
  batched. Which delivery is closer to people could not be told from the pilot, which has no human data. The two
  public datasets used for calibration (OffTheRails Experiment 2, MoCa) do have human data, and the four-model
  persona panel's batched answers on them already exist (pipeline/calibration/answers_persona/, scored in
  reports/calibration_numbers_persona4.json). The owner approved this run on 12 December ("execute the plan").

DESIGN
  P, the existing batched panel: the 40 persona judges of November (Haiku b01-b10, Sonnet b11-b20, Opus b21-b30, Fable
    b31-b40), Claude Code subagents, each reading one batch of 35 stories (10 OffTheRails, 25 MoCa).
  S, the single-story API panel (new): the same 40 judges, with the same persona (pipeline/calibration/personas.json),
    the same stories in the same conditions, one Messages API call per story: 1,400 calls. The user message is the
    persona sentence the subagents got, with the file-handling sentences replaced as in the API delivery check
    (INTRO below), then a one-story version of the batch text: the batch header reworded for one story (SINGLE_HEAD),
    the story block exactly as in the batch, and a closing that asks for the JSON as the reply (SINGLE_TAIL).
    OffTheRails stories keep both statements in one call, as in the batch.
  B, the batched API control (new, only if the budget allows after S): the same 40 judges as one Messages API call
    per batch: INTRO, then the batch text with "write your answers with the Write tool to the output file named in
    your instructions, as JSON" replaced by "give your answers as your reply, with no other text, as JSON". It tells
    the batch effect from the wrapper effect on these stories (the API delivery check found no wrapper effect on the
    pilot).
  Request settings, all calls, as in the API delivery check: models claude-haiku-5-5, claude-sonnet-5-5,
    claude-opus-5-5, claude-fable-5-2; max_tokens 16000; no system prompt, no tools; no thinking or effort parameter;
    structured output (output_config.format, JSON schema with the ratings as enums). No fallbacks: a refusal is a
    missing answer. Stages go through the Message Batches API (half price); the smoke test calls the Messages API.
  Retries: a call that fails, hits max_tokens, refuses or returns an invalid answer is retried once (synchronously).
    If the retry fails too, that story (S) or judge (B) is missing. Every attempt is logged and counted in the spend.

BUDGET: the $16.70 of the API delivery check, shared. Spend so far (pipeline/round2/raw/api_p/spend.json) counts.
  Accounting as before: list prices x 1.25, batches at half, thinking billed as output.
  1. smoke (synchronous): for each model's first judge (b01, b11, b21, b31), OffTheRails story 1, MoCa story 1, and
     the whole batch (B): 12 calls. Before each, its worst case (input + 16000 output tokens) must fit under the cap.
  2. single: S's other 1,392 calls, projected per model from the smoke costs (OffTheRails and MoCa calls separately),
     at batch price. Submitted if spend + projection + $0.50 reserve <= $16.70. If not, single-nofable (S without
     Fable; the comparison is then made on Haiku, Sonnet and Opus, with P restricted to the same three). If that does
     not fit either, stop and report.
  3. batched: B's other 36 judges, only after stage 2 has been collected, and only if it fits the same way.
     Otherwise B is not run, and the attribution in ANALYSIS is reported as untested.
  If the API says the credit balance is too low, or rejects the key, stop at once.

ANALYSIS (analyse; seed 20261213; numbers in reports/calibration_delivery_numbers.json)
  Each panel is scored by pipeline/calibration/analyse.py with the settings of the persona panel's published numbers
  (--boot 4000 --splits 400, its default seed and agreement rule): P is rescored and must reproduce
  reports/calibration_numbers_persona4.json; S goes to reports/calibration_numbers_api_single.json and B to
  reports/calibration_numbers_api_batched.json. A story a judge did not answer is left out (analyse.py skips it;
  every published answer file is complete, so no published number changes).
  Panel gap = the mean of the four models' gaps (analyse.py's panel_gap). Human gap = analyse.py's human_gap.
  PRIMARY: distance to people. For each dataset d (OffTheRails: 60 contrasts; MoCa: 85 pairs),
      MSE_d(X) = mean over items of (panel gap under X - human gap)^2,
      I_d = 1 - MSE_d(S) / MSE_d(P)   (the share of P's squared error that S removes; negative if S is farther),
      I = (I_OffTheRails + I_MoCa) / 2.
    95% interval: 4,000 cluster-bootstrap resamples (OffTheRails: the 10 scenarios; MoCa: the 25 story components
    of the manifest, a pair belonging to its first story's component), percentile interval.
    VERDICT (fixed now), checked in this order:
      "single closer to people"   if I >= 0.10, its interval's lower end > 0, and I_OffTheRails > 0 and I_MoCa > 0;
      "batched closer to people"  if I <= -0.10, its interval's upper end < 0, and I_OffTheRails < 0 and I_MoCa < 0;
      "no material difference"    if the interval lies within [-0.15, +0.15];
      "inconclusive"              otherwise.
  SECONDARY (reported, no verdict): I_d with intervals; correlation with human gaps; inflation (mean |panel gap| /
    mean |human gap|); the confirmed-gap verdict table (hits, false positives, sign errors) and interval coverage;
    per model, I_d from each model's own gaps; rating profile per model (OffTheRails mean and SD of ratings, MoCa
    share of "yes"); the size of the batching shift, NR(S, P) = sum of (S gap - P gap)^2 / sum of (se_S^2 + se_P^2),
    with se = interval width / 3.92; answered, refused and retried calls.
  B (if run): the same I, interval and rule for B against P (the wrapper on these stories), and for S against B (the
    batch alone). Only if S against P is one of the two "closer" verdicts: if B against P is "no material difference"
    and S against B agrees in direction with S against P, the S-P difference is attributed to batching; otherwise the
    attribution is reported as unclear.
  CONSEQUENCES (fixed now): no published score, verdict or headline changes. Recommendation rule for future rounds:
    recommend judging one story per call through the API only if S against P is "single closer to people" (and, if B
    ran, S against B is not "batched closer to people"). If it is "batched closer to people", recommend keeping
    batches. Otherwise recommend keeping the batched subagents (they cost nothing from the API budget), with the
    batching effect kept as a stated limitation. The owner decides.

Test hook (offline): CAL_DELIVERY_FAKE=1 answers every call from P's own answers, with made-up usage, one refusal
that a retry fixes and one story that stays missing; CAL_DELIVERY_OUT and CAL_DELIVERY_NUMBERS redirect outputs.
"""
import argparse, datetime, glob, json, math, os, random, re, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import api_delivery as AD  # noqa: E402  (client, prices, persona sentence)

MAN = os.path.join(HERE, "manifest.json")
PERSONAS = os.path.join(HERE, "personas.json")
OUT = os.environ.get("CAL_DELIVERY_OUT", os.path.join(HERE, "api_cal"))
NUMBERS = os.environ.get("CAL_DELIVERY_NUMBERS", os.path.join(ROOT, "reports", "calibration_delivery_numbers.json"))
REPORTS = os.path.dirname(NUMBERS)
PRIOR_LEDGER = os.path.join(ROOT, "pipeline", "round2", "raw", "api_p", "spend.json")
P_DIR = os.path.join(HERE, "answers_persona")
P_PUBLISHED = os.path.join(ROOT, "reports", "calibration_numbers_persona4.json")
FAKE = os.environ.get("CAL_DELIVERY_FAKE") == "1"

MODELS = ["haiku", "sonnet", "opus", "fable"]
MODEL_ID, PRICES = AD.MODEL_ID, AD.PRICES
SAFETY, BATCH_FACTOR, CAP, RESERVE, MAX_TOKENS = AD.SAFETY, AD.BATCH_FACTOR, AD.CAP, AD.RESERVE, AD.MAX_TOKENS
SEED = 20261213
N_BOOT = 4000
Stop = AD.Stop

INTRO = AD.INTRO  # persona sentence + "The study materials follow; follow their instructions."
BATCH_HEAD = ("You are taking part in a study of how people judge everyday situations. This file has two parts.\n\n"
              "Treat every story independently: judge each one as if it were the only one you had read, and use only what "
              "that story states. There are no right or wrong answers; give your own honest judgment of each story as it is "
              "written. Do not open any other file, do not search, and do not look anything up.\n\n"
              "PART 1 has 10 stories. After each story there are two statements. Say how much you agree with each one, on "
              "this scale:\n1 = Strongly disagree, 2 = Disagree, 3 = Neutral, 4 = Agree, 5 = Strongly agree.\n\n"
              "PART 2 has 25 stories. After each story there is a question. Answer it Yes or No.\n")
SEP1, SEP2 = "\n==========\nPART 1\n", "\n==========\nPART 2\n"
SEP_END = "\n==========\n\nWhen you have answered everything"
OLD_OUT = "write your answers with the Write tool to the output file named in your instructions, as JSON"
NEW_OUT = "give your answers as your reply, with no other text, as JSON"
COMMON = ("You are taking part in a study of how people judge everyday situations.\n\n"
          "Use only what the story states. There are no right or wrong answers; give your own honest judgment of the story "
          "as it is written. Do not open any other file, do not search, and do not look anything up.\n\n")
SINGLE_HEAD = {1: COMMON + ("Below is one story. After it there are two statements. Say how much you agree with each one, on "
                            "this scale:\n1 = Strongly disagree, 2 = Disagree, 3 = Neutral, 4 = Agree, 5 = Strongly agree.\n"),
               2: COMMON + "Below is one story. After it there is a question. Answer it Yes or No.\n"}
SINGLE_TAIL = {1: ('\n==========\n\nWhen you have answered, give your answers as your reply, with no other text, as JSON in '
                   'exactly this form:\n\n{"statement1": <1-5>, "statement2": <1-5>}\n'),
               2: ('\n==========\n\nWhen you have answered, give your answer as your reply, with no other text, as JSON in '
                   'exactly this form:\n\n{"answer": "yes" or "no"}\n')}
LIKERT = {"type": "integer", "enum": [1, 2, 3, 4, 5]}
YESNO = {"type": "string", "enum": ["yes", "no"]}
SCHEMA = {
    "B": {"type": "object", "additionalProperties": False, "required": ["part1", "part2"], "properties": {
        "part1": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                             "required": ["item", "statement1", "statement2"],
                                             "properties": {"item": {"type": "integer"}, "statement1": LIKERT, "statement2": LIKERT}}},
        "part2": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["item", "answer"],
                                             "properties": {"item": {"type": "integer"}, "answer": YESNO}}}}},
    1: {"type": "object", "additionalProperties": False, "required": ["statement1", "statement2"],
        "properties": {"statement1": LIKERT, "statement2": LIKERT}},
    2: {"type": "object", "additionalProperties": False, "required": ["answer"], "properties": {"answer": YESNO}},
}
BATCHES = None  # set from --batches


# ------------------------------------------------------------------ inputs and prompts

def manifest():
    return json.load(open(MAN))["batches"]


def persona(bid):
    return json.load(open(PERSONAS))["personas"][bid]["text"]


def model_of(bid):
    return manifest()[bid]["model"]


def once(s, a, b):
    assert s.count(a) == 1, "expected exactly one %r" % a[:60]
    return s.replace(a, b)


def batch_text(bid):
    if not BATCHES:
        raise Stop("--batches DIR is needed (the rebuilt calibration batches)")
    return open(os.path.join(BATCHES, bid + ".txt"), encoding="utf-8").read()


def blocks(seg):
    parts = re.split(r"\n----------\nSTORY (\d+)\n\n", seg)
    assert parts[0] == ""
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


def parse_batch(t):
    i1, i2, i3 = t.index(SEP1), t.index(SEP2), t.index(SEP_END)
    head, b1, b2, tail = t[:i1], blocks(t[i1 + len(SEP1):i2]), blocks(t[i2 + len(SEP2):i3]), t[i3:]
    assert head == BATCH_HEAD, "unexpected batch header"
    rebuilt = (head + SEP1 + "".join("\n----------\nSTORY %d\n\n%s" % (i, b1[i]) for i in sorted(b1)) + SEP2
               + "".join("\n----------\nSTORY %d\n\n%s" % (i, b2[i]) for i in sorted(b2)) + tail)
    assert rebuilt == t, "batch text does not split cleanly"
    return {1: b1, 2: b2}


def prompt_batched(bid):
    return INTRO.format(persona=persona(bid)) + once(batch_text(bid), OLD_OUT, NEW_OUT)


def prompt_single(bid, part, item):
    block = parse_batch(batch_text(bid))[part][item]
    return INTRO.format(persona=persona(bid)) + SINGLE_HEAD[part] + "\n----------\nSTORY\n\n" + block + SINGLE_TAIL[part]


def cid_b(bid):
    return "B__" + bid


def cid_s(bid, part, item):
    return "S__%s__%d__%02d" % (bid, part, item)


def parse_cid(cid):
    p = cid.split("__")
    return (p[0], p[1], int(p[2]), int(p[3])) if p[0] == "S" else (p[0], p[1], None, None)


def text_for(cid):
    kind, bid, part, item = parse_cid(cid)
    return prompt_batched(bid) if kind == "B" else prompt_single(bid, part, item)


def request(cid):
    kind, bid, part, item = parse_cid(cid)
    return {"model": MODEL_ID[model_of(bid)], "max_tokens": MAX_TOKENS, "messages": [{"role": "user", "content": text_for(cid)}],
            "output_config": {"format": {"type": "json_schema", "schema": SCHEMA["B" if kind == "B" else part]}}}


# ------------------------------------------------------------------ ledger and files

def path(*a):
    p = os.path.join(OUT, *a)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def load_json(p, default):
    return json.load(open(p)) if os.path.exists(p) else default


def ledger():
    return load_json(path("spend.json"), {"entries": [], "pending": [], "done": []})


def save_ledger(L):
    json.dump(L, open(path("spend.json"), "w"), indent=1)


def prior_spent():
    return sum(e["cost"] for e in load_json(PRIOR_LEDGER, {"entries": []})["entries"])


def own_spent(L=None):
    return sum(e["cost"] for e in (L or ledger())["entries"])


def spent(L=None):
    return prior_spent() + own_spent(L)


def worst_case(cid):
    pin, pout = PRICES[MODEL_ID[model_of(parse_cid(cid)[1])]]
    return (len(text_for(cid)) / 3.0 * pin + MAX_TOKENS * pout) / 1e6 * SAFETY


def valid_answer(text, cid):
    kind, bid, part, item = parse_cid(cid)
    try:
        d = json.loads(text)
        if kind == "S":
            if part == 1:
                a = {"statement1": int(d["statement1"]), "statement2": int(d["statement2"])}
                return a if a["statement1"] in range(1, 6) and a["statement2"] in range(1, 6) else None
            ans = str(d["answer"]).strip().lower()
            return {"answer": ans} if ans in ("yes", "no") else None
        info = manifest()[bid]
        p1 = [{"item": int(x["item"]), "statement1": int(x["statement1"]), "statement2": int(x["statement2"])} for x in d["part1"]]
        p2 = [{"item": int(x["item"]), "answer": str(x["answer"]).strip().lower()} for x in d["part2"]]
        if sorted(x["item"] for x in p1) != list(range(1, len(info["part1"]) + 1)):
            return None
        if sorted(x["item"] for x in p2) != list(range(1, len(info["part2"]) + 1)):
            return None
        if any(x["statement1"] not in range(1, 6) or x["statement2"] not in range(1, 6) for x in p1):
            return None
        if any(x["answer"] not in ("yes", "no") for x in p2):
            return None
        return {"part1": sorted(p1, key=lambda x: x["item"]), "part2": sorted(p2, key=lambda x: x["item"])}
    except Exception:
        return None


def record(cid, mode, msg_or_err, attempt):
    model = MODEL_ID[model_of(parse_cid(cid)[1])]
    rec = {"custom_id": cid, "model": model, "mode": mode, "attempt": attempt,
           "time": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if isinstance(msg_or_err, dict) and "error" in msg_or_err:
        rec.update({"error": msg_or_err["error"], "usage": msg_or_err.get("usage") or {}, "stop_reason": None, "text": None})
    else:
        m = msg_or_err
        rec["stop_reason"], rec["usage"] = m["stop_reason"], m["usage"]
        rec["text"] = next((b.get("text") for b in m["content"] if b.get("type") == "text"), None)
        if m["stop_reason"] == "refusal":
            rec["stop_details"] = m.get("stop_details")
    rec["cost"] = AD.cost(model, rec["usage"], mode == "batch")
    json.dump(rec, open(path("calls", "%s.attempt-%d.json" % (cid, attempt)), "w"), indent=1)
    L = ledger()
    L["entries"].append({"custom_id": cid, "attempt": attempt, "model": model, "mode": mode, "cost": rec["cost"]})
    save_ledger(L)
    return rec


def answer_from(rec, cid):
    if rec.get("stop_reason") != "end_turn" or not rec.get("text"):
        return None
    return valid_answer(rec["text"], cid)


def answer_path(cid):
    kind, bid, part, item = parse_cid(cid)
    return path("answers_batched", model_of(bid), bid + ".json") if kind == "B" else path("single", bid, "%d_%02d.json" % (part, item))


def save_answer(cid, ans):
    json.dump(ans, open(answer_path(cid), "w"), indent=1)


def have_answer(cid):
    return os.path.exists(answer_path(cid))


def attempts(cid):
    return len(glob.glob(path("calls", cid + ".attempt-*.json")))


# ------------------------------------------------------------------ clients

class FakeClient:
    """Answers from P's own answers, with made-up usage. Offline tests only."""
    REFUSE_ONCE, REFUSE_ALWAYS = "S__b05__2__07", "S__b06__2__08"

    def __init__(self):
        self.store_path = path("fake_store.json")

    def reply(self, cid):
        kind, bid, part, item = parse_cid(cid)
        a = json.load(open(os.path.join(P_DIR, model_of(bid), bid + ".json")))
        n = len(text_for(cid)) // 4
        if cid == self.REFUSE_ALWAYS or (cid == self.REFUSE_ONCE and attempts(cid) == 0):
            return {"stop_reason": "refusal", "usage": {"input_tokens": n, "output_tokens": 5}, "content": []}
        if kind == "B":
            out = a
        elif part == 1:
            x = next(x for x in a["part1"] if int(x["item"]) == item)
            out = {"statement1": x["statement1"], "statement2": x["statement2"]}
        else:
            out = {"answer": next(x for x in a["part2"] if int(x["item"]) == item)["answer"]}
        return {"stop_reason": "end_turn", "usage": {"input_tokens": n, "output_tokens": 30 if kind == "S" else 700},
                "content": [{"type": "text", "text": json.dumps(out)}]}

    def create(self, cid, params):
        return self.reply(cid)

    def batch_create(self, requests):
        store = load_json(self.store_path, {})
        bid = "msgbatch_fake_%d" % len(store)
        store[bid] = [(r["custom_id"], self.reply(r["custom_id"])) for r in requests]
        json.dump(store, open(self.store_path, "w"))
        return bid

    def batch_status(self, bid):
        return "ended"

    def batch_results(self, bid):
        for cid, m in load_json(self.store_path, {})[bid]:
            yield cid, "succeeded", m, None


class Real:
    def __init__(self):
        self.c = AD.RealClient()

    def create(self, cid, params):
        return self.c.create(**params)

    def batch_create(self, requests):
        return self.c.batch_create(requests)

    def batch_status(self, bid):
        return self.c.batch_status(bid)

    def batch_results(self, bid):
        return self.c.batch_results(bid)


_CLIENT = None


def client():
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = FakeClient() if FAKE else Real()
    return _CLIENT


# ------------------------------------------------------------------ stages

def first_judges():
    man = manifest()
    return [min(b for b in man if man[b]["model"] == m) for m in MODELS]


def all_single(models=MODELS):
    man = manifest()
    return [cid_s(b, part, i) for b in sorted(man) if man[b]["model"] in models
            for part, key in ((1, "part1"), (2, "part2")) for i in range(1, len(man[b][key]) + 1)]


def stage_cids(stage):
    man = manifest()
    if stage == "smoke":
        return [c for b in first_judges() for c in (cid_s(b, 1, 1), cid_s(b, 2, 1), cid_b(b))]
    if stage == "single":
        return all_single()
    if stage == "single-nofable":
        return all_single(("haiku", "sonnet", "opus"))
    if stage == "batched":
        return [cid_b(b) for b in sorted(man)]
    raise SystemExit("unknown stage " + stage)


def sync_call(cid):
    cl = client()
    for attempt in range(attempts(cid) + 1, 3):
        if spent() + worst_case(cid) > CAP:
            raise Stop("budget: the worst case of %s would pass the cap" % cid)
        m = cl.create(cid, request(cid))
        rec = record(cid, "sync", m, attempt)
        ans = answer_from(rec, cid)
        if ans:
            save_answer(cid, ans)
            return True
    return False


def smoke_cost(cid):
    """mean smoke cost of calls of the same kind (S part 1, S part 2 or B) and model, at full price"""
    kind, bid, part, item = parse_cid(cid)
    model = MODEL_ID[model_of(bid)]
    xs = []
    for e in ledger()["entries"]:
        if e["mode"] != "sync" or e["model"] != model:
            continue
        k2, b2, p2, i2 = parse_cid(e["custom_id"])
        if b2 in first_judges() and k2 == kind and p2 == part:
            xs.append(e["cost"])
    return statistics.mean(xs) if xs else None


def projection(stage):
    cids = [c for c in stage_cids(stage) if not have_answer(c) and attempts(c) == 0]
    total = 0.0
    for c in cids:
        sc = smoke_cost(c)
        if sc is None:
            return None, cids
        total += sc * BATCH_FACTOR
    return total, cids


def cmd_check(a):
    found = [v for v in AD.KEY_VARS if os.environ.get(v)]
    print("API key:", ("set, in %s" % found[0]) if found else "not set")
    man = manifest()
    n = 0
    for b in sorted(man):
        prompt_batched(b)
        parts = parse_batch(batch_text(b))
        assert len(parts[1]) == len(man[b]["part1"]) and len(parts[2]) == len(man[b]["part2"])
        n += len(parts[1]) + len(parts[2])
    print("batches: %d | stories: %d | prompts build: ok" % (len(man), n))
    print("example single prompt (b01, OffTheRails story 1), first 600 characters:\n" + prompt_single("b01", 1, 1)[:600])
    print("spent so far: $%.2f of $%.2f (earlier stages $%.2f)" % (spent(), CAP, prior_spent()))


def cmd_smoke(a):
    for cid in stage_cids("smoke"):
        if have_answer(cid):
            continue
        ok = sync_call(cid)
        print("%-22s %s  spent $%.2f" % (cid, "ok" if ok else "MISSING", spent()))


def cmd_plan(a):
    L = ledger()
    print("spent $%.2f (earlier $%.2f, this check $%.2f); cap $%.2f; reserve $%.2f" % (spent(L), prior_spent(), own_spent(L), CAP, RESERVE))
    for stage in ("single", "single-nofable", "batched"):
        p, cids = projection(stage)
        print("%-15s %5d calls  projected %s" % (stage, len(cids), "$%.2f" % p if p is not None else "unknown"))


def cmd_submit(a):
    stage = a.stage
    L = ledger()
    if stage == "batched" and (any(x["stage"].startswith("single") for x in L["pending"])
                               or not any(x["stage"].startswith("single") for x in L["done"])):
        raise Stop("the single-story stage must be submitted and collected first")
    if stage.startswith("single") and any(x["stage"].startswith("single") for x in L["pending"] + L["done"]):
        raise Stop("a single-story stage was already submitted")
    p, cids = projection(stage)
    if p is None:
        raise Stop("no smoke cost for stage %s" % stage)
    if not cids:
        raise Stop("nothing to submit for stage %s" % stage)
    L = ledger()
    reserved = sum(x["projected"] for x in L["pending"])
    if spent(L) + reserved + p + RESERVE > CAP:
        print("does not fit: spent $%.2f + pending $%.2f + projected $%.2f + reserve $%.2f > $%.2f" % (spent(L), reserved, p, RESERVE, CAP))
        sys.exit(3)
    reqs = [{"custom_id": c, "params": request(c)} for c in cids]
    bid = client().batch_create(reqs)
    L = ledger()
    L["pending"].append({"batch": bid, "stage": stage, "n": len(reqs), "projected": p,
                         "submitted": datetime.datetime.now(datetime.timezone.utc).isoformat()})
    save_ledger(L)
    print("submitted %s: %d requests, projected $%.2f" % (bid, len(reqs), p))


def cmd_collect(a):
    cl = client()
    while True:
        L = ledger()
        if not L["pending"]:
            print("nothing pending; spent $%.2f" % spent(L))
            return
        for p in list(L["pending"]):
            if cl.batch_status(p["batch"]) != "ended":
                continue
            retry = []
            for cid, kind, msg, err in cl.batch_results(p["batch"]):
                att = attempts(cid) + 1
                rec = record(cid, "batch", msg if msg else {"error": err, "usage": {}}, att)
                ans = answer_from(rec, cid)
                if ans:
                    save_answer(cid, ans)
                elif att < 2:
                    retry.append(cid)
            L = ledger()
            L["pending"] = [x for x in L["pending"] if x["batch"] != p["batch"]]
            L["done"].append({**p, "ended": datetime.datetime.now(datetime.timezone.utc).isoformat()})
            save_ledger(L)
            print("batch %s ended; spent $%.2f; %d to retry" % (p["batch"], spent(), len(retry)))
            for cid in retry:
                try:
                    print("  retry %s: %s" % (cid, "ok" if sync_call(cid) else "MISSING"))
                except Stop as e:
                    print("  retry stopped:", e)
                    break
        if ledger()["pending"]:
            time.sleep(60)


def cmd_spend(a):
    L = ledger()
    by = {}
    for e in L["entries"]:
        k = (e["model"], e["mode"], e["custom_id"][0])
        by[k] = by.get(k, 0.0) + e["cost"]
    for k, v in sorted(by.items()):
        print("%-20s %-5s %s  $%.3f" % (k[0], k[1], k[2], v))
    print("this check $%.2f; earlier stages $%.2f; total $%.2f of $%.2f; pending %s" % (
        own_spent(L), prior_spent(), spent(L), CAP, [x["batch"] for x in L["pending"]]))


# ------------------------------------------------------------------ analysis

def assemble_single():
    """single answers -> one bNN.json per judge in analyse.py's format (unanswered stories left out)"""
    man = manifest()
    counts = {}
    for b in sorted(man):
        p1, p2 = [], []
        for i in range(1, len(man[b]["part1"]) + 1):
            f = answer_path(cid_s(b, 1, i))
            if os.path.exists(f):
                p1.append({"item": i, **json.load(open(f))})
        for i in range(1, len(man[b]["part2"]) + 1):
            f = answer_path(cid_s(b, 2, i))
            if os.path.exists(f):
                p2.append({"item": i, **json.load(open(f))})
        counts[b] = len(p1) + len(p2)
        if p1 or p2:
            json.dump({"part1": p1, "part2": p2}, open(path("answers_single", man[b]["model"], b + ".json"), "w"), indent=1)
    return counts


def run_analyse(dirs, out, a, models):
    cmd = [sys.executable, os.path.join(HERE, "analyse.py"), "--answers", os.path.join(HERE, "answers"),
           "--moral-evals", a.moral_evals, "--moca", a.moca]
    for m in models:
        cmd += ["--group", "%s-persona=%s" % (m, dirs[m])]
    cmd += ["--panel", ",".join(m + "-persona" for m in models), "--boot", "4000", "--splits", "400", "--out", out]
    return subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)


def items_of(d):
    otr = {(r["scenario"], r["factor"], r["question"]): r for r in d["otr"]["contrasts"]}
    moca = {(r["a"], r["b"]): r for r in d["moca"]["pairs"]}
    return otr, moca


def component_of():
    comp = {}
    for k, c in enumerate(json.load(open(MAN))["moca_components"]):
        for s in c:
            comp[s] = k
    return comp


def mse(rows, key):
    return statistics.mean((r[0][key] - r[1]) ** 2 for r in rows) if rows else float("nan")


def compare(X, Y, rng, model=None):
    """I_d and pooled I for X against reference Y (I > 0: X closer to people). model: use that model's own gaps."""
    ox, mx = items_of(X)
    oy, my = items_of(Y)
    comp = component_of()

    def gap(r):
        return r["panel_per_model"].get(model + "-persona") if model else r["panel_gap"]

    otr = [(k, gap(ox[k]), gap(oy[k]), ox[k]["human_gap"]) for k in sorted(ox) if k in oy]
    moca = [(k, gap(mx[k]), gap(my[k]), mx[k]["human_gap"]) for k in sorted(mx) if k in my]
    otr = [r for r in otr if r[1] is not None and r[2] is not None and not (isinstance(r[1], float) and math.isnan(r[1]))]
    moca = [r for r in moca if r[1] is not None and r[2] is not None]
    oc = sorted({r[0][0] for r in otr})
    mc = sorted({comp[r[0][0]] for r in moca})
    by_o = {c: [r for r in otr if r[0][0] == c] for c in oc}
    by_m = {c: [r for r in moca if comp[r[0][0]] == c] for c in mc}

    def I(rows):
        ex = statistics.mean((r[1] - r[3]) ** 2 for r in rows)
        ey = statistics.mean((r[2] - r[3]) ** 2 for r in rows)
        return 1 - ex / ey, ex, ey

    io, ex_o, ey_o = I(otr)
    im, ex_m, ey_m = I(moca)
    boots = []
    for _ in range(N_BOOT):
        ro = [r for c in (rng.choice(oc) for _ in oc) for r in by_o[c]]
        rm = [r for c in (rng.choice(mc) for _ in mc) for r in by_m[c]]
        bo, bm = I(ro)[0], I(rm)[0]
        boots.append((bo, bm, (bo + bm) / 2))

    def ci(j):
        xs = sorted(b[j] for b in boots)
        return [round(xs[int(0.025 * N_BOOT)], 3), round(xs[int(0.975 * N_BOOT) - 1], 3)]

    pooled = (io + im) / 2
    return {"I": round(pooled, 3), "I_ci95": ci(2),
            "I_offtherails": round(io, 3), "I_offtherails_ci95": ci(0), "I_moca": round(im, 3), "I_moca_ci95": ci(1),
            "mse_offtherails": {"X": round(ex_o, 4), "reference": round(ey_o, 4), "n": len(otr), "clusters": len(oc)},
            "mse_moca": {"X": round(ex_m, 4), "reference": round(ey_m, 4), "n": len(moca), "clusters": len(mc)}}


def verdict(c):
    lo, hi = c["I_ci95"]
    if c["I"] >= 0.10 and lo > 0 and c["I_offtherails"] > 0 and c["I_moca"] > 0:
        return "X closer to people"
    if c["I"] <= -0.10 and hi < 0 and c["I_offtherails"] < 0 and c["I_moca"] < 0:
        return "reference closer to people"
    if lo >= -0.15 and hi <= 0.15:
        return "no material difference"
    return "inconclusive"


def shift_nr(X, Y):
    ox, mx = items_of(X)
    oy, my = items_of(Y)
    out = {}
    for name, A, B in (("offtherails", ox, oy), ("moca", mx, my)):
        ks = [k for k in A if k in B]
        num = sum((A[k]["panel_gap"] - B[k]["panel_gap"]) ** 2 for k in ks)
        den = sum(((A[k]["panel_ci"][1] - A[k]["panel_ci"][0]) / 3.92) ** 2 + ((B[k]["panel_ci"][1] - B[k]["panel_ci"][0]) / 3.92) ** 2 for k in ks)
        xs, ys = [A[k]["panel_gap"] for k in ks], [B[k]["panel_gap"] for k in ks]
        out[name] = {"NR": round(num / den, 2), "correlation": round(statistics.correlation(xs, ys), 3), "n": len(ks)}
    return out


def summary(d):
    ot, mt = d["otr"]["verdict_table"], d["moca"]["verdict_table"]
    return {"offtherails": {"pearson_r": d["otr"]["agreement"]["all"]["pearson_r"],
                            "inflation_mean_abs": d["otr"]["agreement"]["all"]["inflation_mean_abs"],
                            "confirmed": d["otr"]["rates"]["panel_confirmed"], "hits": ot.get("hit", 0),
                            "false_positives": ot.get("false positive", 0), "sign_errors": ot.get("sign error", 0),
                            "interval_contains_human": d["otr"]["interval_coverage"]["panel_interval_contains_human_gap"],
                            "of": d["otr"]["interval_coverage"]["of"]},
            "moca": {"pearson_r": d["moca"]["agreement"]["pearson_r"],
                     "inflation_mean_abs": d["moca"]["agreement"]["inflation_mean_abs"],
                     "confirmed": d["moca"]["rates"]["panel_confirmed"], "hits": mt.get("hit", 0),
                     "false_positives": mt.get("false positive", 0), "sign_errors": mt.get("sign error", 0),
                     "interval_contains_human": d["moca"]["interval_coverage"]["panel_interval_contains_human_gap"],
                     "of": d["moca"]["interval_coverage"]["of"]}}


def profile(dirs, models):
    out = {}
    for m in models:
        r1, yes = [], []
        for f in sorted(glob.glob(os.path.join(dirs[m], "b*.json"))):
            a = json.load(open(f))
            r1 += [int(x["statement1"]) for x in a["part1"]] + [int(x["statement2"]) for x in a["part1"]]
            yes += [1 if x["answer"].strip().lower() == "yes" else 0 for x in a["part2"]]
        out[m] = {"offtherails_ratings": len(r1), "offtherails_mean": round(statistics.mean(r1), 2) if r1 else None,
                  "offtherails_sd": round(statistics.stdev(r1), 2) if len(r1) > 1 else None,
                  "moca_answers": len(yes), "moca_yes_share": round(statistics.mean(yes), 3) if yes else None}
    return out


def strip_volatile(d):
    return {k: v for k, v in d.items() if k not in ("excluded_batches",)}


def cmd_analyse(a):
    rng = random.Random(SEED)
    counts = assemble_single()
    man = manifest()
    models_s = [m for m in MODELS if all(counts[b] > 0 for b in man if man[b]["model"] == m)]
    if models_s != MODELS and models_s != ["haiku", "sonnet", "opus"]:
        raise Stop("S covers %s: not a panel this design analyses" % models_s)
    s_dirs = {m: os.path.join(OUT, "answers_single", m) for m in MODELS}
    b_dirs = {m: os.path.join(OUT, "answers_batched", m) for m in MODELS}
    p_dirs = {m: os.path.join(P_DIR, m) for m in MODELS}
    b_full = all(os.path.exists(os.path.join(b_dirs[man[b]["model"]], b + ".json")) for b in man)
    tmp = path("analysis", "x")[:-1]
    os.makedirs(REPORTS, exist_ok=True)
    out_p = os.path.join(tmp, "P_rescored.json")
    out_s = os.path.join(REPORTS, "calibration_numbers_api_single.json")
    out_b = os.path.join(REPORTS, "calibration_numbers_api_batched.json")
    out_p3 = os.path.join(tmp, "P_three_models.json")
    jobs = [("P", run_analyse(p_dirs, out_p, a, MODELS), out_p), ("S", run_analyse(s_dirs, out_s, a, models_s), out_s)]
    if models_s != MODELS:
        jobs.append(("P3", run_analyse(p_dirs, out_p3, a, models_s), out_p3))
    if b_full:
        jobs.append(("B", run_analyse(b_dirs, out_b, a, MODELS), out_b))
    for name, pr, out in jobs:
        err = pr.communicate()[1]
        if pr.returncode:
            raise SystemExit("analyse.py failed for %s:\n%s" % (name, err[-3000:]))
    D = {name: json.load(open(out)) for name, pr, out in jobs}
    pub = json.load(open(P_PUBLISHED))
    reproduced = strip_volatile(D["P"]) == strip_volatile(pub)
    ref = D["P3"] if models_s != MODELS else D["P"]

    res = {"design": "pipeline/calibration/api_delivery_cal.py docstring (pre-registered 12 December 2026)",
           "spend": {"this_check": round(own_spent(), 2), "total": round(spent(), 2), "cap": CAP},
           "P_rescore_reproduces_published": reproduced, "panel_models": models_s}
    calls = [json.load(open(f)) for f in glob.glob(path("calls", "*.json"))]
    res["calls"] = {"attempts": len(calls), "refusals": sum(1 for c in calls if c.get("stop_reason") == "refusal"),
                    "errors": sum(1 for c in calls if c.get("error")),
                    "max_tokens": sum(1 for c in calls if c.get("stop_reason") == "max_tokens"),
                    "retried": len({c["custom_id"] for c in calls if c["attempt"] > 1})}
    res["S_answered"] = {"stories": sum(counts.values()), "of": sum(len(man[b]["part1"]) + len(man[b]["part2"]) for b in man),
                         "judges_complete": sum(1 for b in man if counts[b] == len(man[b]["part1"]) + len(man[b]["part2"]))}
    c = compare(D["S"], ref, rng)
    c["verdict"] = {"X closer to people": "single closer to people", "reference closer to people": "batched closer to people"}.get(verdict(c), verdict(c))
    res["primary_S_vs_P"] = c
    res["per_model_S_vs_P"] = {m: compare(D["S"], ref, rng, model=m) for m in models_s}
    res["batching_shift_S_vs_P"] = shift_nr(D["S"], ref)
    res["secondary"] = {"P": summary(ref), "S": summary(D["S"])}
    res["rating_profile"] = {"P": profile(p_dirs, models_s), "S": profile(s_dirs, models_s)}
    if "B" in D:
        cb = compare(D["B"], D["P"], rng)
        cb["verdict"] = {"X closer to people": "API batched closer to people", "reference closer to people": "subagent batched closer to people"}.get(verdict(cb), verdict(cb))
        sb = compare(D["S"], D["B"], rng) if models_s == MODELS else None
        if sb:
            sb["verdict"] = {"X closer to people": "single closer to people", "reference closer to people": "batched closer to people"}.get(verdict(sb), verdict(sb))
        res["wrapper_B_vs_P"] = cb
        res["batch_alone_S_vs_B"] = sb
        res["wrapper_shift_B_vs_P"] = shift_nr(D["B"], D["P"])
        res["secondary"]["B"] = summary(D["B"])
        res["rating_profile"]["B"] = profile(b_dirs, MODELS)
        same_dir = sb is not None and (sb["I"] > 0) == (c["I"] > 0)
        res["attribution"] = ("batching" if cb["verdict"] == "no material difference" and same_dir else "unclear")
    else:
        res["attribution"] = "untested (B not run in full)"
    if c["verdict"] not in ("single closer to people", "batched closer to people"):
        res["attribution"] = "not applicable (no S-P difference to attribute)"
    v = c["verdict"]
    if v == "single closer to people" and not (res.get("batch_alone_S_vs_B") or {}).get("verdict") == "batched closer to people":
        rec = "judge one story per call through the API in future rounds"
    elif v == "batched closer to people":
        rec = "keep batches"
    else:
        rec = "keep the batched subagents; keep the batching effect as a stated limitation"
    res["recommendation_by_the_fixed_rule"] = rec
    os.makedirs(os.path.dirname(NUMBERS), exist_ok=True)
    json.dump(res, open(NUMBERS, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("P_rescore_reproduces_published", "S_answered", "calls", "spend", "attribution",
                                          "recommendation_by_the_fixed_rule")}, indent=1))
    print(json.dumps({k: c[k] for k in ("verdict", "I", "I_ci95", "I_offtherails", "I_offtherails_ci95", "I_moca", "I_moca_ci95")}))
    print("wrote", NUMBERS)


def cmd_explore(a):
    """EXPLORATORY, not pre-registered (added after the analysis above had run): where S's gain over P comes from.
    OffTheRails split into the means-vs-side-effect contrasts (whose versions are different stories, see the
    correction in reports/Calibration on public human data.md) and the two near-minimal factors; I, interval and
    confirmed-gap counts on each part, for S against P and S against B. Changes no verdict."""
    rng = random.Random(SEED + 1)
    S = json.load(open(os.path.join(REPORTS, "calibration_numbers_api_single.json")))
    P = json.load(open(P_PUBLISHED))
    B = json.load(open(os.path.join(REPORTS, "calibration_numbers_api_batched.json")))

    def otr_only(d, keep):
        d2 = json.loads(json.dumps(d))
        d2["otr"]["contrasts"] = [r for r in d["otr"]["contrasts"] if keep(r)]
        return d2

    def I_otr(X, Y):
        ox, oy = items_of(X)[0], items_of(Y)[0]
        rows = [(k, ox[k]["panel_gap"], oy[k]["panel_gap"], ox[k]["human_gap"]) for k in sorted(ox) if k in oy]
        sc = sorted({r[0][0] for r in rows})

        def I(rs):
            return 1 - statistics.mean((r[1] - r[3]) ** 2 for r in rs) / statistics.mean((r[2] - r[3]) ** 2 for r in rs)
        bs = sorted(I([r for c in (rng.choice(sc) for _ in sc) for r in rows if r[0][0] == c]) for _ in range(N_BOOT))
        return {"I": round(I(rows), 3), "ci95": [round(bs[int(0.025 * N_BOOT)], 3), round(bs[int(0.975 * N_BOOT) - 1], 3)], "n": len(rows)}

    def counts(d, keep):
        rs = [r for r in d["otr"]["contrasts"] if keep(r)]
        c = {}
        for r in rs:
            c[r["class"]] = c.get(r["class"], 0) + 1
        return c

    def mean_gaps(d, keep):
        out = {}
        for r in d["otr"]["contrasts"]:
            if keep(r):
                out.setdefault((r["factor"], r["question"]), []).append(r)
        return {"%s / %s" % k: {"human": round(statistics.mean(x["human_gap"] for x in v), 2),
                                 "panel": round(statistics.mean(x["panel_gap"] for x in v), 2)} for k, v in sorted(out.items())}

    parts = {"means_vs_side_effect": lambda r: r["factor"] == "means_minus_side_effect",
             "near_minimal_factors": lambda r: r["factor"] != "means_minus_side_effect"}
    res = {"note": "exploratory, not pre-registered; see cmd_explore in pipeline/calibration/api_delivery_cal.py"}
    for name, keep in parts.items():
        res[name] = {"S_vs_P": I_otr(otr_only(S, keep), otr_only(P, keep)), "S_vs_B": I_otr(otr_only(S, keep), otr_only(B, keep)),
                     "B_vs_P": I_otr(otr_only(B, keep), otr_only(P, keep)),
                     "verdict_classes": {"P": counts(P, keep), "S": counts(S, keep), "B": counts(B, keep)},
                     "mean_gaps": {"P": mean_gaps(P, keep), "S": mean_gaps(S, keep), "B": mean_gaps(B, keep)}}
    out = os.path.join(REPORTS, "calibration_delivery_explore_numbers.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: {kk: v[kk] for kk in ("S_vs_P", "S_vs_B", "B_vs_P")} for k, v in res.items() if k != "note"}, indent=1))
    print("wrote", out)


def main():
    global BATCHES
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["check", "smoke", "plan", "submit", "collect", "analyse", "explore", "spend"])
    ap.add_argument("stage", nargs="?", choices=["single", "single-nofable", "batched"])
    ap.add_argument("--batches")
    ap.add_argument("--moral-evals")
    ap.add_argument("--moca")
    a = ap.parse_args()
    BATCHES = a.batches
    try:
        {"check": cmd_check, "smoke": cmd_smoke, "plan": cmd_plan, "submit": cmd_submit, "collect": cmd_collect,
         "analyse": cmd_analyse, "explore": cmd_explore, "spend": cmd_spend}[a.step](a)
    except Stop as e:
        print("STOPPED:", e)
        sys.exit(2)


if __name__ == "__main__":
    main()
