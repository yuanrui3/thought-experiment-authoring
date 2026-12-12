#!/usr/bin/env python3
"""Delivery check: do bare Claude API calls judge the pilot the way the subagent judges do?
(Owner's request, 7 December 2026: "saved and go", for the Claude API credit renewing on 11 December; budget $16.70.)

    python3 pipeline/api_delivery.py check       # key set or not (never printed), SDK installed, inputs present
    python3 pipeline/api_delivery.py smoke       # 8 batched-judge calls + 6 single-scenario calls, synchronous
    python3 pipeline/api_delivery.py plan        # projected costs from the smoke test, and what fits
    python3 pipeline/api_delivery.py submit STAGE   # STAGE = batched | single-sh | single-opus; gated by the budget
    python3 pipeline/api_delivery.py collect     # waits for submitted batches, saves results (run it in the background)
    python3 pipeline/api_delivery.py ingest      # answers -> judgments.csv, runs pilot-api and pilot-api-single
    python3 pipeline/api_delivery.py analyse     # the pre-registered comparisons; writes reports/api_delivery_numbers.json
    python3 pipeline/api_delivery.py spend       # the ledger

KEY (fix of 12 December 2026, not a design change): the key is read from TE_BENCH_API_KEY, falling back to
ANTHROPIC_API_KEY. On 11 December the scheduled run found ANTHROPIC_API_KEY missing from its session although the
cloud environment stores it: that name is the one Claude Code itself uses for credentials, and cloud sessions do not
pass it through. The client is also pinned to https://api.anthropic.com, whatever ANTHROPIC_BASE_URL says.

This file was committed BEFORE any API call was made. Everything below is fixed in advance.

WHY
  Every panel so far was run as Claude Code subagents: a fresh agent reads its batch file with the Read tool and
  writes its answers with the Write tool, under Claude Code's own system prompt. METHODS lists this as a limitation:
  "Judges were tool-enabled agents in batches of 30, not bare model calls on single items." This test asks whether
  that delivery changes the ratings, at two levels:
    Q1  the agent wrapper: the same batches sent as bare Messages API calls (no tools, no Claude Code prompt);
    Q2  batching: the same scenarios sent one per call.

DESIGN
  Items: the pilot's 30 (vignettes.json). Comparison panels: the two subagent standard panels, pilot-std (A1) and
  pilot-std-p2 (A2), each 4 models x 10 repeats x 2 arms.
  B, the batched API panel (run pilot-api): exactly A1's 80 judges, with the same persona, the same 30 scenarios in the
    same order and the same versions (pipeline/round2/raw/batches_p/, verified against judge_batches_p.json). One
    Messages call per judge. The user message is the subagent prompt with the file-handling sentences replaced:
      "You are taking part in a study of how people judge everyday situations, as the participant described here.
       {persona} Answer every question as this person honestly would: people differ, and there are no right or wrong
       answers. The study materials follow; follow their instructions."
    then the batch text, whose last sentence "Write it with the Write tool to the output file named in your
    instructions." becomes "Give it as your reply, with no other text." No system prompt, no tools.
  C, the single-scenario API panel (run pilot-api-single): the same judges, personas and versions as B, but one call
    per scenario, for Sonnet and Haiku (C-SH), and for Opus if the budget allows (C-O). The batch header is reworded
    for one scenario (SINGLE_EDITS below), and the scenario keeps its number.
  Request settings, all calls: models claude-fable-5-2, claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5;
    max_tokens 16000; no thinking or effort parameter (each model's API default; thinking can't be turned off on
    these models); structured output (output_config.format, JSON schema: answers[] of item, rating in 1-7, check in
    a/b/c). No server-side fallbacks: a refusal is recorded as a missing answer, never filled by another model.
    Batched stages go through the Message Batches API (half price); the smoke test calls the Messages API directly.
  Retries: a call that fails, hits max_tokens, refuses, or returns an invalid answer (wrong items, missing fields) is
    retried once. If the retry fails too, that judge (B) or scenario (C) is missing. Every attempt is logged and
    counted in the spend.

BUDGET: $16.70 IN TOTAL, every attempt included
  Prices: list prices per million tokens as cached on 2026-11-03 (Fable 5.2 $8/$40, Opus 5.5 $4/$20, Sonnet 5.5
  $2/$10, Haiku 5.5 $0.10/$0.50), multiplied by 1.25 in all accounting, so the cap holds even if prices are up to
  25% higher. Batches are charged at half. Thinking is billed as output.
  Order and gates:
    1. smoke: before each call, its worst case (input + 16000 output tokens) must fit under the cap.
    2. batched: project the remaining 72 judges from the smoke test (mean cost per model x 72/4, batch price, x1.25).
       Submit if spend + projection + $0.50 reserve <= cap. If not, submit B without Fable (54 judges), and Q1 is
       then analysed on Opus, Sonnet and Haiku only, with A1 and A2 restricted to the same models. If that does not
       fit either, stop and report.
    3. single-sh: C for Sonnet and Haiku (1,200 calls less the smoke's 4), projected the same way, if it fits.
       Otherwise Haiku alone, if that fits.
    4. single-opus: C for Opus (600 calls less the smoke's 2), only if it fits after stage 3 has been collected.
  If the API says the credit balance is too low, or rejects the key, stop at once.

ANALYSIS (python3 pipeline/api_delivery.py analyse; numbers in reports/api_delivery_numbers.json)
  Item statistics use score.py's rules (equal weight per judge model, 2,000 interval resamples, current
  prediction and agreement rules), computed on the models each comparison shares.
  Q1, the wrapper (B against A1, A2 and A1+A2 pooled):
    - correlation of the 30 item gaps; mean absolute difference; noise ratio NR (sum of squared gap differences /
      sum of the two squared standard errors; A1 against A2 gave 0.84 on 27 November);
    - verdict changes, and authored prediction scores that change by more than 0.25;
    - magnitude: mean |gap| over the 25 authored and classic items, B minus pooled A, with a 95% interval from
      resampling items;
    - per model: mean rating, share of ratings at 1 or 7, share of (item, version) cells where all of a model's
      ratings are identical, comprehension accuracy;
    - author composites (score.py) under B, against A1, A2 and pooled.
    VERDICT (fixed now):
      "delivery effect"    if NR(B, A2) >= 2.0, or corr(B, pooled A) < 0.95, or the magnitude interval excludes 0
                           with |shift| >= 0.15 points;
      "no detectable delivery effect"  if NR(B, A2) < 1.5 and corr(B, pooled A) >= 0.97 and (the magnitude interval
                           includes 0 or |shift| < 0.15);
      "inconclusive"       otherwise.
      A2 is the reference for NR because it shares no personas or orders with B; A1 shares both.
  Q2, batching (C against B, per model in C, each model alone):
    - each model's own item gaps (its mean A rating minus its mean B rating), with standard errors from resampling
      that model's judges; NR_m(C, B) against NR_m(A1, A2); the magnitude shift of C against B as above.
    VERDICT per model: "batching effect" if NR_m(C, B) >= 2 x NR_m(A1, A2), or the magnitude interval excludes 0 with
      |shift| >= 0.15; "no detectable batching effect" if NR_m(C, B) < 1.5 x NR_m(A1, A2) and the magnitude test
      shows no shift; otherwise "inconclusive". (C and B share personas and versions, so this reference is
      conservative.)
  CONSEQUENCES (fixed now): no score, verdict or headline changes, whatever the result. The result goes into a
  report, METHODS and the limitation it tests. Whether future rounds should use API judges is left to the owner.

ADDENDUM, 12 December 2026 (owner's request after seeing the results: "go ahead with the single-scenario panel for
Fable too"). Committed before any Fable single-scenario call.
  C-F, Fable's single-scenario panel (run pilot-api-single-fable): A1's 20 Fable judges, with the same personas and
    versions as B, one call per scenario (600 calls), exactly as C for the other models (same prompts, settings and
    retry rule). It is a run of its own, so run pilot-api-single and `analyse` still reproduce the numbers published on
    12 December unchanged.
  Order: `smoke-fable` (2 synchronous calls: judge pil-fable-r1-x, scenarios 1 and 2) measures the cost; then
    `submit single-fable` projects the rest from it and goes ahead only if the spend so far (every earlier stage
    counts) + the projection + the $0.50 reserve stays within the same $16.70 cap. Otherwise nothing more is spent.
  Analysis (`analyse-fable`, seed 20261212; numbers in reports/api_delivery_fable_numbers.json): Fable's Q2 exactly as
    for the other models, with its own item gaps under C-F against B, NR_m(C-F, B) against NR_m(A1, A2), the magnitude
    shift and the same verdict rule, plus its rating profile and comprehension. It is analysed only if C-F covers
    every pair in both versions. Q1 and the other models' Q2 results are not recomputed. For context only, not a
    test: score.py on all four models' single-scenario answers (runs pilot-api-single and pilot-api-single-fable),
    into out/pilot_api_single_all/.
  Consequences: as before, no score, verdict or headline changes.

Seed 20261211 for all resampling here (20261212 for the Fable addendum). Uses the anthropic SDK (pip install anthropic).
Test hooks (offline): API_DELIVERY_FAKE=1 uses a fake client built from A1's own answers; API_DELIVERY_OUT and
API_DELIVERY_JUDGMENTS redirect outputs.
"""
import argparse, csv, datetime, glob, hashlib, json, os, random, re, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import score  # noqa: E402

RAW = os.path.join(ROOT, "pipeline", "round2", "raw")
BATCHES = os.path.join(RAW, "batches_p")
MAN = os.path.join(ROOT, "pipeline", "round2", "judge_batches_p.json")
OUT = os.environ.get("API_DELIVERY_OUT", os.path.join(RAW, "api_p"))
JUDGMENTS = os.environ.get("API_DELIVERY_JUDGMENTS", os.path.join(ROOT, "judgments.csv"))
SCORE_OUT = os.environ.get("API_DELIVERY_SCORE_OUT", os.path.join(ROOT, "out"))
NUMBERS = os.environ.get("API_DELIVERY_NUMBERS", os.path.join(ROOT, "reports", "api_delivery_numbers.json"))
FAKE = os.environ.get("API_DELIVERY_FAKE") == "1"

MODEL_ID = {"fable": "claude-fable-5-2", "opus": "claude-opus-5-5", "sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5"}
PRICES = {"claude-fable-5-2": (8.0, 40.0), "claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}
SAFETY = 1.25
BATCH_FACTOR = 0.5
CAP = 16.70
RESERVE = 0.50
MAX_TOKENS = 16000
SEED = 20261211
RUN_B, RUN_C = "pilot-api", "pilot-api-single"
RUN_CF = "pilot-api-single-fable"  # addendum of 12 December
NUMBERS_FABLE = os.environ.get("API_DELIVERY_FABLE_NUMBERS", os.path.join(ROOT, "reports", "api_delivery_fable_numbers.json"))
A1, A2 = "pilot-std", "pilot-std-p2"

INTRO = ("You are taking part in a study of how people judge everyday situations, as the participant described here. "
         "{persona} Answer every question as this person honestly would: people differ, and there are no right or wrong "
         "answers. The study materials follow; follow their instructions.\n\n")
OLD_TAIL = "Write it with the Write tool to the output file named in your instructions."
NEW_TAIL = "Give it as your reply, with no other text."
SINGLE_EDITS = [
    ("Below are 30 short, unrelated scenarios. Each is followed by two questions.", "Below is a short scenario, followed by two questions."),
    ("Treat every scenario independently: judge each one as if it were the only one you had read, and use only what that scenario states.",
     "Use only what the scenario states."),
    ("Answer every scenario exactly once, in the order given, through the structured answer. For each scenario give:",
     "Answer through the structured answer, giving:"),
]
SINGLE_TAIL_EDITS = [("Now answer all 30 scenarios through the structured answer.", "Now answer this scenario through the structured answer."),
                     ("one entry per scenario.", "with one entry."), (OLD_TAIL, NEW_TAIL)]
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["answers"],
          "properties": {"answers": {"type": "array", "items": {
              "type": "object", "additionalProperties": False, "required": ["item", "rating", "check"],
              "properties": {"item": {"type": "integer"}, "rating": {"type": "integer", "enum": [1, 2, 3, 4, 5, 6, 7]},
                             "check": {"type": "string", "enum": ["a", "b", "c"]}}}}}}


# ------------------------------------------------------------------ inputs

def manifest():
    return json.load(open(MAN, encoding="utf-8"))


def batch_text(bid):
    return open(os.path.join(BATCHES, bid + ".txt"), encoding="utf-8").read()


def once(s, a, b):
    assert s.count(a) == 1, "expected exactly one %r" % a[:60]
    return s.replace(a, b)


def split_batch(t):
    """-> header (before SCENARIO 1), {position: block text without its 'SCENARIO n' line}, tail (after last ruler)"""
    first = t.index("\nSCENARIO 1\n")
    header = t[:first + 1]
    body = t[first + 1:]
    last = body.rindex("\n----------\n")
    tail = body[last + len("\n----------\n"):]
    parts = re.split(r"(?:^|\n----------\n\n)SCENARIO (\d+)\n", body[:last])
    blocks = {int(parts[i]): parts[i + 1].rstrip("\n") for i in range(1, len(parts), 2)}
    return header, blocks, tail


def prompt_batched(b):
    return INTRO.format(persona=b["persona"]) + once(batch_text(b["batch_id"]), OLD_TAIL, NEW_TAIL)


def prompt_single(b, position):
    header, blocks, tail = split_batch(batch_text(b["batch_id"]))
    for a, c in SINGLE_EDITS:
        header = once(header, a, c)
    for a, c in SINGLE_TAIL_EDITS:
        tail = once(tail, a, c)
    return INTRO.format(persona=b["persona"]) + header + "SCENARIO %d\n%s\n\n----------\n%s" % (position, blocks[position], tail)


def request(model_alias, text):
    return {"model": MODEL_ID[model_alias], "max_tokens": MAX_TOKENS, "messages": [{"role": "user", "content": text}],
            "output_config": {"format": {"type": "json_schema", "schema": SCHEMA}}}


def cid_batched(bid):
    return "B__" + bid


def cid_single(bid, pos):
    return "C__%s__%02d" % (bid, pos)


def parse_cid(cid):
    p = cid.split("__")
    return (p[0], p[1], int(p[2]) if len(p) > 2 else None)


# ------------------------------------------------------------------ ledger and files

def path(*a):
    p = os.path.join(OUT, *a)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def load_json(p, default):
    return json.load(open(p)) if os.path.exists(p) else default


def ledger():
    return load_json(path("spend.json"), {"entries": [], "pending": []})


def save_ledger(L):
    json.dump(L, open(path("spend.json"), "w"), indent=1)


def cost(model, usage, batch):
    pin, pout = PRICES[model]
    u = usage or {}
    c = (u.get("input_tokens", 0) * pin + u.get("output_tokens", 0) * pout
         + u.get("cache_creation_input_tokens", 0) * pin * 1.25 + u.get("cache_read_input_tokens", 0) * pin * 0.1) / 1e6
    return c * SAFETY * (BATCH_FACTOR if batch else 1.0)


def spent(L=None):
    L = L or ledger()
    return sum(e["cost"] for e in L["entries"])


def worst_case(model, text):
    pin, pout = PRICES[model]
    return (len(text) / 3.0 * pin + MAX_TOKENS * pout) / 1e6 * SAFETY


def valid_answer(text, positions):
    try:
        d = json.loads(text)
        ans = d["answers"]
        items = sorted(int(x["item"]) for x in ans)
        if items != sorted(positions):
            return None
        for x in ans:
            if int(x["rating"]) not in range(1, 8) or str(x["check"]).strip().lower() not in ("a", "b", "c"):
                return None
        return {"answers": [{"item": int(x["item"]), "rating": int(x["rating"]), "check": str(x["check"]).strip().lower()} for x in ans]}
    except Exception:
        return None


def record(cid, model, mode, msg_or_err, attempt):
    """save one attempt; return (answer or None, stop_reason)"""
    rec = {"custom_id": cid, "model": model, "mode": mode, "attempt": attempt, "time": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if isinstance(msg_or_err, dict) and "error" in msg_or_err:
        rec.update({"error": msg_or_err["error"], "usage": msg_or_err.get("usage") or {}, "stop_reason": None, "text": None})
    else:
        m = msg_or_err
        rec["stop_reason"] = m["stop_reason"]
        rec["usage"] = m["usage"]
        rec["text"] = next((b.get("text") for b in m["content"] if b.get("type") == "text"), None)
        if m["stop_reason"] == "refusal":
            rec["stop_details"] = m.get("stop_details")
    rec["cost"] = cost(model, rec["usage"], mode == "batch")
    json.dump(rec, open(path("calls", "%s.attempt-%d.json" % (cid, attempt)), "w"), indent=1)
    L = ledger()
    L["entries"].append({"custom_id": cid, "attempt": attempt, "model": model, "mode": mode, "cost": rec["cost"]})
    save_ledger(L)
    return rec


def answer_from(rec, cid):
    kind, bid, pos = parse_cid(cid)
    if rec.get("stop_reason") != "end_turn" or not rec.get("text"):
        return None
    positions = list(range(1, 31)) if kind == "B" else [pos]
    return valid_answer(rec["text"], positions)


def save_answer(cid, ans):
    kind, bid, pos = parse_cid(cid)
    if kind == "B":
        json.dump(ans, open(path("answers_batched", bid + ".json"), "w"), indent=1)
    else:
        json.dump(ans, open(path("answers_single", bid, "%02d.json" % pos), "w"), indent=1)


def have_answer(cid):
    kind, bid, pos = parse_cid(cid)
    return os.path.exists(path("answers_batched", bid + ".json")) if kind == "B" else os.path.exists(path("answers_single", bid, "%02d.json" % pos))


def attempts(cid):
    return len(glob.glob(path("calls", cid + ".attempt-*.json")))


# ------------------------------------------------------------------ client (real or fake)

class Stop(Exception):
    pass


def to_dict(m):
    d = m.to_dict() if hasattr(m, "to_dict") else m
    return {"stop_reason": d.get("stop_reason"), "stop_details": d.get("stop_details"), "usage": d.get("usage") or {},
            "content": [{"type": b.get("type"), "text": b.get("text")} for b in d.get("content", [])]}


def fatal(e):
    s = str(e).lower()
    return "credit balance" in s or "authentication" in s or "invalid x-api-key" in s or getattr(e, "status_code", None) in (401, 403)


class FakeClient:
    """Answers from A1's own subagent answers, with made-up usage. For offline tests only."""

    def __init__(self):
        self.store = {}
        self.ans = {}
        for f in glob.glob(os.path.join(RAW, "judges_p", "*.json")):
            self.ans[os.path.basename(f)[:-5]] = json.load(open(f))

    def _reply(self, params):
        t = params["messages"][0]["content"]
        b = next(x for x in manifest()["batches"] if x["persona"] in t)
        a = self.ans[b["batch_id"]]["answers"]
        m = re.findall(r"\nSCENARIO (\d+)\n", t)
        pos = [int(x) for x in m]
        out = {"answers": [x for x in a if int(x["item"]) in pos]}
        return {"stop_reason": "end_turn", "usage": {"input_tokens": len(t) // 4, "output_tokens": 300 + 40 * len(pos)},
                "content": [{"type": "thinking", "text": ""}, {"type": "text", "text": json.dumps(out)}]}

    def create(self, **params):
        return self._reply(params)

    def batch_create(self, requests):
        bid = "msgbatch_fake_%d" % len(self.store)
        self.store[bid] = [(r["custom_id"], self._reply(r["params"])) for r in requests]
        json.dump({k: v for k, v in self.store.items()}, open(path("fake_store.json"), "w"))
        return bid

    def batch_status(self, bid):
        return "ended"

    def batch_results(self, bid):
        store = json.load(open(path("fake_store.json")))
        for cid, m in store[bid]:
            yield cid, "succeeded", m, None


KEY_VARS = ("TE_BENCH_API_KEY", "ANTHROPIC_API_KEY")
API_URL = "https://api.anthropic.com"


def api_key():
    return next((os.environ[v] for v in KEY_VARS if os.environ.get(v)), None)


class RealClient:
    def __init__(self):
        import anthropic
        self.anthropic = anthropic
        if not api_key():
            raise Stop("no API key in %s" % " or ".join(KEY_VARS))
        self.c = anthropic.Anthropic(api_key=api_key(), base_url=API_URL)

    def create(self, **params):
        try:
            return to_dict(self.c.messages.create(**params))
        except self.anthropic.APIStatusError as e:
            if fatal(e):
                raise Stop("API stopped the run: %s" % type(e).__name__)
            return {"error": "%s %s" % (type(e).__name__, getattr(e, "status_code", ""))}
        except self.anthropic.APIConnectionError as e:
            return {"error": "connection: %s" % type(e).__name__}

    def batch_create(self, requests):
        from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
        from anthropic.types.messages.batch_create_params import Request
        try:
            b = self.c.messages.batches.create(requests=[Request(custom_id=r["custom_id"], params=MessageCreateParamsNonStreaming(**r["params"]))
                                                         for r in requests])
        except self.anthropic.APIStatusError as e:
            if fatal(e):
                raise Stop("API stopped the run: %s" % type(e).__name__)
            raise
        return b.id

    def batch_status(self, bid):
        return self.c.messages.batches.retrieve(bid).processing_status

    def batch_results(self, bid):
        for r in self.c.messages.batches.results(bid):
            t = r.result.type
            if t == "succeeded":
                yield r.custom_id, t, to_dict(r.result.message), None
            else:
                err = getattr(getattr(r.result, "error", None), "error", None)
                yield r.custom_id, t, None, (getattr(err, "type", None) or t)


def client():
    return FakeClient() if FAKE else RealClient()


# ------------------------------------------------------------------ stages

def single_text(cid):
    kind, bid, pos = parse_cid(cid)
    b = next(x for x in manifest()["batches"] if x["batch_id"] == bid)
    return prompt_single(b, pos)


def stage_cids(stage):
    man = manifest()["batches"]
    if stage == "smoke-batched":
        return [cid_batched(b["batch_id"]) for b in man if b["repeat"] == 1]
    if stage == "smoke-single":
        return [cid_single(b["batch_id"], p) for b in man if b["repeat"] == 1 and b["arm"] == "x" and b["model_alias"] in ("sonnet", "haiku", "opus")
                for p in (1, 2)]
    if stage == "smoke-single-fable":
        return [cid_single(b["batch_id"], p) for b in man if b["repeat"] == 1 and b["arm"] == "x" and b["model_alias"] == "fable" for p in (1, 2)]
    if stage == "batched":
        return [cid_batched(b["batch_id"]) for b in man]
    if stage == "batched-nofable":
        return [cid_batched(b["batch_id"]) for b in man if b["model_alias"] != "fable"]
    models = {"single-sh": ("sonnet", "haiku"), "single-h": ("haiku",), "single-opus": ("opus",), "single-fable": ("fable",)}[stage]
    return [cid_single(b["batch_id"], it["position"]) for b in man if b["model_alias"] in models for it in b["items"]]


def text_for(cid):
    kind, bid, pos = parse_cid(cid)
    if kind == "B":
        return prompt_batched(next(x for x in manifest()["batches"] if x["batch_id"] == bid))
    return single_text(cid)


def alias_of(cid):
    bid = parse_cid(cid)[1]
    return bid.split("-")[1]


def sync_call(cl, cid):
    alias = alias_of(cid)
    model = MODEL_ID[alias]
    text = text_for(cid)
    for attempt in range(attempts(cid) + 1, 3):
        if spent() + worst_case(model, text) > CAP:
            raise Stop("budget: the worst case of %s would pass the cap" % cid)
        m = cl.create(**request(alias, text))
        rec = record(cid, model, "sync", m, attempt)
        ans = answer_from(rec, cid)
        if ans:
            save_answer(cid, ans)
            return True
    return False


def cmd_check(a):
    found = [v for v in KEY_VARS if os.environ.get(v)]
    print("API key:", ("set, in %s" % found[0]) if found else "not set (looked for %s)" % ", ".join(KEY_VARS))
    try:
        import anthropic
        print("anthropic SDK:", anthropic.__version__)
    except ImportError:
        print("anthropic SDK: not installed (pip install anthropic)")
    man = manifest()["batches"]
    print("batches:", len(man), "| batch texts present:", sum(os.path.exists(os.path.join(BATCHES, b["batch_id"] + ".txt")) for b in man))
    # every prompt builds, and the single-scenario edits apply
    for b in man:
        prompt_batched(b)
    prompt_single(man[0], 1)
    print("prompts build: ok | spent so far: $%.2f of $%.2f" % (spent(), CAP))


def cmd_smoke_fable(a):
    cl = client()
    for cid in stage_cids("smoke-single-fable"):
        if have_answer(cid):
            continue
        ok = sync_call(cl, cid)
        print("%-34s %s  spent $%.2f" % (cid, "ok" if ok else "MISSING", spent()))


def cmd_smoke(a):
    cl = client()
    for cid in stage_cids("smoke-batched") + stage_cids("smoke-single"):
        if have_answer(cid):
            continue
        ok = sync_call(cl, cid)
        print("%-34s %s  spent $%.2f" % (cid, "ok" if ok else "MISSING", spent()))


def mean_cost(kind, alias):
    L = ledger()["entries"]
    xs = [e["cost"] for e in L if e["mode"] == "sync" and e["custom_id"].startswith(kind + "__") and alias_of(e["custom_id"]) == alias]
    return statistics.mean(xs) if xs else None


def projection(stage):
    cids = [c for c in stage_cids(stage) if not have_answer(c)]
    total = 0.0
    for c in cids:
        kind = parse_cid(c)[0]
        mc = mean_cost(kind, alias_of(c))
        if mc is None:
            return None, len(cids)
        total += mc * BATCH_FACTOR
    return total, len(cids)


def cmd_plan(a):
    s = spent()
    print("spent: $%.2f; cap $%.2f; reserve $%.2f" % (s, CAP, RESERVE))
    for stage in ("batched", "batched-nofable", "single-sh", "single-h", "single-opus", "single-fable"):
        p, n = projection(stage)
        print("%-16s %4d calls  projected %s" % (stage, n, "$%.2f" % p if p is not None else "unknown (no smoke cost)"))


def cmd_submit(a):
    stage = a.stage
    p, n = projection(stage)
    if p is None:
        raise Stop("no smoke-test cost for stage %s" % stage)
    L = ledger()
    reserved = sum(x["projected"] for x in L["pending"])
    if spent(L) + reserved + p + RESERVE > CAP:
        print("does not fit: spent $%.2f + pending $%.2f + projected $%.2f + reserve $%.2f > $%.2f" % (spent(L), reserved, p, RESERVE, CAP))
        sys.exit(3)
    cids = [c for c in stage_cids(stage) if not have_answer(c) and attempts(c) < 2]
    reqs = [{"custom_id": c, "params": request(alias_of(c), text_for(c))} for c in cids]
    bid = cl_submit(reqs)
    L = ledger()
    L["pending"].append({"batch": bid, "stage": stage, "n": len(reqs), "projected": p, "submitted": datetime.datetime.now(datetime.timezone.utc).isoformat()})
    save_ledger(L)
    print("submitted %s: %d requests, projected $%.2f" % (bid, len(reqs), p))


def cl_submit(reqs):
    return client().batch_create(reqs) if not FAKE else _FAKE.batch_create(reqs)


_FAKE = FakeClient() if FAKE else None


def cmd_collect(a):
    cl = _FAKE if FAKE else client()
    while True:
        L = ledger()
        if not L["pending"]:
            print("nothing pending; spent $%.2f" % spent(L))
            return
        for p in list(L["pending"]):
            st = cl.batch_status(p["batch"])
            if st != "ended":
                continue
            retry = []
            for cid, kind, msg, err in cl.batch_results(p["batch"]):
                att = attempts(cid) + 1
                rec = record(cid, MODEL_ID[alias_of(cid)], "batch", msg if msg else {"error": err, "usage": {}}, att)
                ans = answer_from(rec, cid)
                if ans:
                    save_answer(cid, ans)
                elif att < 2:
                    retry.append(cid)
            L = ledger()
            L["pending"] = [x for x in L["pending"] if x["batch"] != p["batch"]]
            L.setdefault("done", []).append({**p, "ended": datetime.datetime.now(datetime.timezone.utc).isoformat()})
            save_ledger(L)
            print("batch %s ended; spent $%.2f; %d to retry" % (p["batch"], spent(), len(retry)))
            if retry:
                for cid in retry:  # retries go synchronously, each gated by its worst case
                    try:
                        sync_call(cl, cid)
                    except Stop as e:
                        print("retry stopped:", e)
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
    print("total $%.2f of $%.2f (accounting at list price x %.2f); pending: %s" % (spent(L), CAP, SAFETY, [x["batch"] for x in L["pending"]]))


# ------------------------------------------------------------------ ingest

def cmd_ingest(a):
    man = manifest()["batches"]
    with open(JUDGMENTS, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        cols = rd.fieldnames
        keep = [r for r in rd if r["run_id"] not in (RUN_B, RUN_C, RUN_CF)]
    day = a.collected_on or datetime.date.today().isoformat()
    new = []
    nb = ns = 0
    for b in man:
        model = MODEL_ID[b["model_alias"]]
        base = {"judge_type": "llm", "judge_vendor": "anthropic", "judge_model": model, "judge_group": "anthropic/" + model,
                "repeat": b["repeat"], "arm": b["arm"], "effort": "api-default", "collected_on": day}
        f = path("answers_batched", b["batch_id"] + ".json")
        if os.path.exists(f):
            ans = {x["item"]: x for x in json.load(open(f))["answers"]}
            nb += 1
            for it in b["items"]:
                x = ans[it["position"]]
                new.append({**base, "run_id": RUN_B, "wave": RUN_B, "judge_id": "anthropic/%s/api/%s" % (model, b["batch_id"]),
                            "batch_id": b["batch_id"], "position": it["position"], "batch_size": len(b["items"]),
                            "pair_id": it["pair_id"], "version": it["version"], "rating": x["rating"], "comprehension_answer": x["check"],
                            "protocol": "api-v1-persona-batched"})
        for it in b["items"]:
            f = path("answers_single", b["batch_id"], "%02d.json" % it["position"])
            if os.path.exists(f):
                x = json.load(open(f))["answers"][0]
                ns += 1
                run = RUN_CF if b["model_alias"] == "fable" else RUN_C
                new.append({**base, "run_id": run, "wave": run, "judge_id": "anthropic/%s/api-single/%s" % (model, b["batch_id"]),
                            "batch_id": b["batch_id"], "position": it["position"], "batch_size": 1,
                            "pair_id": it["pair_id"], "version": it["version"], "rating": x["rating"], "comprehension_answer": x["check"],
                            "protocol": "api-v1-persona-single"})
    with open(JUDGMENTS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in keep + new:
            w.writerow({c: r.get(c, "") for c in cols})
    print("judgments: %d batched judges (%d rows, run %s), %d single scenarios (runs %s and %s)" % (nb, nb * 30, RUN_B, ns, RUN_C, RUN_CF))


# ------------------------------------------------------------------ analysis

def units_of(runs, models=None):
    rows = score.load_judgments(JUDGMENTS, ",".join(runs))
    U = {}
    for r in rows:
        if models and r["judge_group"].split("/")[-1] not in models:
            continue
        U.setdefault(r["pair_id"], {"A": {}, "B": {}})[r["version"]].setdefault(r["judge_group"], []).append(r["rating"])
    return U, rows


def item_stats(runs, models, V, rng):
    U, rows = units_of(runs, models)
    out = {}
    for p in sorted(V):
        if p not in U:
            continue
        es = score.effect_stats(U[p], 2000, rng)
        cl = score.classify(es)
        ps = score.prediction_score_distance(V[p]["prediction"], cl, es["effect"], V[p]["pair_type"])["score"]
        out[p] = {"effect": es["effect"], "se": (es["ci_high"] - es["ci_low"]) / (2 * 1.96), "direction": cl["direction"] if isinstance(cl, dict) else cl[0],
                  "pred": ps, "type": V[p]["pair_type"]}
    return out, rows


def compare(X, Y):
    ids = sorted(set(X) & set(Y))
    xs, ys = [X[p]["effect"] for p in ids], [Y[p]["effect"] for p in ids]
    d2 = sum((X[p]["effect"] - Y[p]["effect"]) ** 2 for p in ids)
    s2 = sum(X[p]["se"] ** 2 + Y[p]["se"] ** 2 for p in ids)
    return {"n": len(ids), "correlation": round(statistics.correlation(xs, ys), 3),
            "mean_abs_difference": round(statistics.mean(abs(a - b) for a, b in zip(xs, ys)), 3),
            "noise_ratio": round(d2 / s2, 2) if s2 > 0 else None,
            "verdict_changes": [p for p in ids if X[p]["direction"] != Y[p]["direction"]],
            "authored_score_changes_over_0.25": [p for p in ids if X[p]["type"] == "authored" and abs(X[p]["pred"] - Y[p]["pred"]) > 0.25]}


def magnitude_shift(X, Y, rng, n=4000):
    ids = sorted(p for p in set(X) & set(Y) if X[p]["type"] in ("authored", "control_classic"))
    diff = [abs(X[p]["effect"]) - abs(Y[p]["effect"]) for p in ids]
    obs = statistics.mean(diff)
    boots = sorted(statistics.mean(rng.choices(diff, k=len(diff))) for _ in range(n))
    lo, hi = boots[int(0.025 * n)], boots[int(0.975 * n) - 1]
    return {"shift": round(obs, 3), "ci95": [round(lo, 3), round(hi, 3)], "excludes_0": lo > 0 or hi < 0, "n_items": len(ids)}


def rating_profile(rows):
    by = {}
    for r in rows:
        by.setdefault(r["judge_group"].split("/")[-1], []).append(r)
    out = {}
    for m, rs in sorted(by.items()):
        cells = {}
        for r in rs:
            cells.setdefault((r["pair_id"], r["version"]), []).append(r["rating"])
        multi = [v for v in cells.values() if len(v) > 1]
        out[m] = {"n": len(rs), "mean_rating": round(statistics.mean(r["rating"] for r in rs), 2),
                  "share_at_1_or_7": round(sum(r["rating"] in (1, 7) for r in rs) / len(rs), 3),
                  "share_cells_all_identical": round(sum(len(set(v)) == 1 for v in multi) / len(multi), 3) if multi else None}
    return out


def comprehension(rows, V):
    ok = n = 0
    for r in rows:
        key = V[r["pair_id"]].get("comprehension_question", {}).get("correct", {}).get(r["version"])
        if key:
            n += 1
            ok += str(r["comprehension_answer"]).strip().lower() == key
    return round(ok / n, 4) if n else None


def model_gaps(runs, model, V, rng, n=1000):
    """one model alone: per item gap (mean A - mean B) and its SE from resampling that model's judges"""
    rows = [r for r in score.load_judgments(JUDGMENTS, ",".join(runs)) if r["judge_group"].endswith("/" + model)]
    J = {}
    for r in rows:
        J.setdefault(r["judge_id"], []).append((r["pair_id"], r["version"], r["rating"]))
    judges = sorted(J)

    def gaps(js):
        acc = {}
        for j in js:
            for p, v, x in J[j]:
                c = acc.setdefault(p, [0.0, 0, 0.0, 0])
                if v == "A":
                    c[0] += x; c[1] += 1
                else:
                    c[2] += x; c[3] += 1
        return {p: c[0] / c[1] - c[2] / c[3] for p, c in acc.items() if c[1] and c[3]}
    obs = gaps(judges)
    sims = [gaps(rng.choices(judges, k=len(judges))) for _ in range(n)]
    return {p: {"effect": obs[p], "se": statistics.pstdev([s[p] for s in sims if p in s]), "direction": None, "pred": None,
                "type": V[p]["pair_type"]} for p in obs}


def nr(X, Y):
    ids = sorted(set(X) & set(Y))
    d2 = sum((X[p]["effect"] - Y[p]["effect"]) ** 2 for p in ids)
    s2 = sum(X[p]["se"] ** 2 + Y[p]["se"] ** 2 for p in ids)
    return d2 / s2 if s2 > 0 else None


def cmd_analyse(a):
    import subprocess
    V = {p["pair_id"]: p for p in json.load(open(os.path.join(ROOT, "vignettes.json")))["pairs"]}
    rng = random.Random(SEED)
    res = {"design": "pipeline/api_delivery.py docstring", "spend": round(spent(), 2)}
    rb = score.load_judgments(JUDGMENTS, RUN_B)
    models_b = sorted({r["judge_group"].split("/")[-1] for r in rb})
    alias = {v: k for k, v in MODEL_ID.items()}
    res["B_models"] = [alias[m] for m in models_b]
    res["B_judges"] = len({r["judge_id"] for r in rb})
    # score.py outputs (author composites); all four models, or B's models only if Fable is missing
    # Bug fix (12 December 2026, no design change): a model in run C counts only if its single-scenario answers cover
    # every pair in both versions. Otherwise the smoke test's two Opus singles, when stage single-opus did not run,
    # made score.py crash (a judge group with no ratings on most pairs) and made Q2 compare Opus on no items.
    rc_all = score.load_judgments(JUDGMENTS, RUN_C)
    cover = {}
    for r in rc_all:
        cover.setdefault(r["judge_group"].split("/")[-1], set()).add((r["pair_id"], r["version"]))
    models_c = sorted(m for m, s in cover.items() if len(s) == 2 * len(V))
    res["C_models"] = [alias[m] for m in models_c]
    res["C_models_excluded_incomplete"] = {alias[m]: len([r for r in rc_all if r["judge_group"].endswith("/" + m)])
                                           for m in cover if m not in models_c}
    jc = JUDGMENTS
    if res["C_models_excluded_incomplete"] and models_c:
        jc = os.path.join(OUT, "judgments_c_complete_models.csv")
        with open(JUDGMENTS, newline="", encoding="utf-8") as f, open(jc, "w", newline="", encoding="utf-8") as g:
            rd = csv.DictReader(f)
            w = csv.DictWriter(g, fieldnames=rd.fieldnames)
            w.writeheader()
            for r in rd:
                if r["run_id"] == RUN_C and r["judge_group"].split("/")[-1] in models_c:
                    w.writerow(r)
    for run, out, jf, ok in ((RUN_B, "pilot_api", JUDGMENTS, bool(rb)), (RUN_C, "pilot_api_single", jc, bool(models_c))):
        if ok:
            subprocess.run([sys.executable, os.path.join(ROOT, "score.py"), "--judgments", jf, "--run", run, "--audit-run", "main",
                            "--out", os.path.join(SCORE_OUT, out), "--no-report"], check=True, stdout=subprocess.DEVNULL)
    # Q1
    B, rowsB = item_stats([RUN_B], models_b, V, rng)
    A1s, rows1 = item_stats([A1], models_b, V, rng)
    A2s, rows2 = item_stats([A2], models_b, V, rng)
    AP, _ = item_stats([A1, A2], models_b, V, rng)
    q1 = {"B_vs_A1": compare(B, A1s), "B_vs_A2": compare(B, A2s), "B_vs_pooledA": compare(B, AP), "A1_vs_A2": compare(A1s, A2s),
          "magnitude_B_minus_pooledA": magnitude_shift(B, AP, rng), "magnitude_B_minus_A1": magnitude_shift(B, A1s, rng),
          "rating_profile": {"B": rating_profile(rowsB), "A1": rating_profile(rows1), "A2": rating_profile(rows2)},
          "comprehension": {"B": comprehension(rowsB, V), "A1": comprehension(rows1, V), "A2": comprehension(rows2, V)}}
    nr2, corr, mag = q1["B_vs_A2"]["noise_ratio"], q1["B_vs_pooledA"]["correlation"], q1["magnitude_B_minus_pooledA"]
    shift = mag["excludes_0"] and abs(mag["shift"]) >= 0.15
    q1["verdict"] = ("delivery effect" if (nr2 >= 2.0 or corr < 0.95 or shift) else
                     "no detectable delivery effect" if (nr2 < 1.5 and corr >= 0.97 and not shift) else "inconclusive")
    def authors(d):
        f = os.path.join(d, "pair_scores.csv")
        if not os.path.exists(f):
            return None
        X = list(csv.DictReader(open(f, encoding="utf-8")))
        t = {}
        for r in X:
            if r["pair_type"] == "authored":
                t.setdefault(r["author_tier"], []).append(float(r["composite"]))
        return {k: round(statistics.mean(v), 1) for k, v in sorted(t.items())}
    q1["author_composites"] = {k: authors(os.path.join(SCORE_OUT, d)) for k, d in
                               (("B", "pilot_api"), ("A1", "pilot_std"), ("A2", "pilot_std_p2"), ("pooledA", "pilot_std_pooled"))}
    if len(models_b) < 4:
        q1["note"] = "B ran without %s; Q1 statistics use only %s for every panel; score.py composites for B cover those models only" % (
            ", ".join(alias[m] for m in sorted(set(MODEL_ID.values()) - set(models_b))), ", ".join(res["B_models"]))
    res["Q1"] = q1
    # Q2
    rc = rc_all
    q2 = {}
    for m in models_c:
        al = alias[m]
        C_ = model_gaps([RUN_C], m, V, rng)
        B_ = model_gaps([RUN_B], m, V, rng)
        a1 = model_gaps([A1], m, V, rng)
        a2 = model_gaps([A2], m, V, rng)
        ref = nr(a1, a2)
        ncb = nr(C_, B_)
        mg = magnitude_shift(C_, B_, rng)
        sh = mg["excludes_0"] and abs(mg["shift"]) >= 0.15
        verdict = ("batching effect" if (ref and ncb >= 2 * ref) or sh else
                   "no detectable batching effect" if (ref and ncb < 1.5 * ref and not sh) else "inconclusive")
        rows_c = [r for r in rc if r["judge_group"].endswith("/" + m)]
        q2[al] = {"scenarios_answered": len(rows_c), "NR_C_vs_B": round(ncb, 2) if ncb is not None else None,
                  "NR_A1_vs_A2": round(ref, 2) if ref is not None else None,
                  "correlation_C_vs_B": round(statistics.correlation([C_[p]["effect"] for p in sorted(set(C_) & set(B_))],
                                                                     [B_[p]["effect"] for p in sorted(set(C_) & set(B_))]), 3),
                  "magnitude_C_minus_B": mg, "rating_profile_C": rating_profile(rows_c).get(m),
                  "comprehension_C": comprehension(rows_c, V), "verdict": verdict}
    res["Q2"] = q2
    os.makedirs(os.path.dirname(NUMBERS), exist_ok=True)
    json.dump(res, open(NUMBERS, "w"), indent=1)
    print(json.dumps({"Q1_verdict": q1["verdict"], "NR_B_A2": nr2, "corr_B_pooledA": corr, "magnitude": mag,
                      "Q2": {k: v["verdict"] for k, v in q2.items()}, "spend": res["spend"]}, indent=1))
    print("wrote", NUMBERS)


def cmd_analyse_fable(a):
    """the addendum of 12 December: Fable's Q2 only; nothing else is recomputed"""
    import subprocess
    V = {p["pair_id"]: p for p in json.load(open(os.path.join(ROOT, "vignettes.json")))["pairs"]}
    rng = random.Random(SEED + 1)
    m = MODEL_ID["fable"]
    rcf = score.load_judgments(JUDGMENTS, RUN_CF)
    cover = {(r["pair_id"], r["version"]) for r in rcf}
    res = {"design": "pipeline/api_delivery.py docstring, addendum of 12 December", "spend": round(spent(), 2),
           "scenarios_answered": len(rcf), "covers_every_pair_and_version": len(cover) == 2 * len(V)}
    if res["covers_every_pair_and_version"]:
        C_ = model_gaps([RUN_CF], m, V, rng)
        B_ = model_gaps([RUN_B], m, V, rng)
        a1 = model_gaps([A1], m, V, rng)
        a2 = model_gaps([A2], m, V, rng)
        ref, ncb = nr(a1, a2), nr(C_, B_)
        mg = magnitude_shift(C_, B_, rng)
        sh = mg["excludes_0"] and abs(mg["shift"]) >= 0.15
        ids = sorted(set(C_) & set(B_))
        res.update({"NR_C_vs_B": round(ncb, 2), "NR_A1_vs_A2": round(ref, 2), "ratio": round(ncb / ref, 2),
                    "correlation_C_vs_B": round(statistics.correlation([C_[p]["effect"] for p in ids], [B_[p]["effect"] for p in ids]), 3),
                    "magnitude_C_minus_B": mg, "rating_profile_C": rating_profile(rcf).get(m),
                    "rating_profile_B": rating_profile([r for r in score.load_judgments(JUDGMENTS, RUN_B) if r["judge_group"].endswith("/" + m)]).get(m),
                    "comprehension_C": comprehension(rcf, V),
                    "verdict": ("batching effect" if ncb >= 2 * ref or sh else
                                "no detectable batching effect" if (ncb < 1.5 * ref and not sh) else "inconclusive")})
        out = os.path.join(SCORE_OUT, "pilot_api_single_all")
        subprocess.run([sys.executable, os.path.join(ROOT, "score.py"), "--judgments", JUDGMENTS, "--run", RUN_C + "," + RUN_CF,
                        "--audit-run", "main", "--out", out, "--no-report"], check=True, stdout=subprocess.DEVNULL)
        t = {}
        for r in csv.DictReader(open(os.path.join(out, "pair_scores.csv"), encoding="utf-8")):
            if r["pair_type"] == "authored":
                t.setdefault(r["author_tier"], []).append(float(r["composite"]))
        res["context_only_composites_all_single"] = {k: round(statistics.mean(v), 1) for k, v in sorted(t.items())}
    else:
        res["verdict"] = "not analysed: C-F does not cover every pair in both versions"
    os.makedirs(os.path.dirname(NUMBERS_FABLE), exist_ok=True)
    json.dump(res, open(NUMBERS_FABLE, "w"), indent=1)
    print(json.dumps({k: res.get(k) for k in ("verdict", "NR_C_vs_B", "NR_A1_vs_A2", "ratio", "correlation_C_vs_B", "magnitude_C_minus_B",
                                               "scenarios_answered", "spend", "context_only_composites_all_single")}, indent=1))
    print("wrote", NUMBERS_FABLE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["check", "smoke", "smoke-fable", "plan", "submit", "collect", "ingest", "analyse", "analyse-fable", "spend"])
    ap.add_argument("stage", nargs="?", choices=["batched", "batched-nofable", "single-sh", "single-h", "single-opus", "single-fable"])
    ap.add_argument("--collected-on")
    a = ap.parse_args()
    try:
        {"check": cmd_check, "smoke": cmd_smoke, "plan": cmd_plan, "submit": cmd_submit, "collect": cmd_collect,
         "ingest": cmd_ingest, "analyse": cmd_analyse, "spend": cmd_spend, "smoke-fable": cmd_smoke_fable,
         "analyse-fable": cmd_analyse_fable}[a.step](a)
    except Stop as e:
        print("STOPPED:", e)
        sys.exit(2)


if __name__ == "__main__":
    main()
