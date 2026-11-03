#!/usr/bin/env python3
"""
Test runner for Poro 2 text adaptation via Ollama.

  python run_tests.py try             # one generation printed to screen, not saved (see try --help)
  python run_tests.py run --dry-run   # show how many runs the grid contains
  python run_tests.py run             # run everything not yet done (safe to stop and restart)
  python run_tests.py summary         # automatic metrics per condition
  python run_tests.py export          # blind rating sheet + key for human raters

Requires: Python 3.9+, `pip install requests`, Ollama running locally.
Models with a slash in the name ("google/...") go to OpenRouter instead; set OPENROUTER_API_KEY.
"""
import argparse, csv, hashlib, itertools, json, os, random, re, statistics, time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import requests

# ================= EXPERIMENT CONFIGURATION: edit for each round =================
EXPERIMENT = "e12_v5_gpt61_sol"           # results go to results/<EXPERIMENT>/
# OpenRouter drops unsupported settings: Claude 5.x ignores temperature, repeat penalty and seed;
# GPT-6.x ignores temperature and repeat penalty but uses the seed
MODEL = "openai/gpt-6.1-sol"   # Ollama: "poro2" (Q4_K_M), "poro2_Q8" (Q8_0), "gemma4:12b"; OpenRouter ids contain "/"
PROMPT_VERSIONS = ["v5"]                  # folders under prompts/
LEVELS = ["A1", "A2", "B1", "B2"]                     # files under prompts/<version>/levels/, else prompts/levels/
TEMPERATURES = [0.2]
REPEAT_PENALTIES = [1.1]                  # e3: 1.0 vs 1.1 made no visible difference
SEEDS = [1]                               # e11-: one sample per condition for the extra API models
FIXED_OPTIONS = {"num_ctx": 8192, "num_predict": 1500}
OPENROUTER_PROVIDER = {"ignore": ["google-ai-studio"]}   # e10: Google's Gemma endpoint kept failing (429/500/504)
# Sonnet 5.5 can't disable reasoning, so keep it minimal and out of the output. Gemma: {"enabled": False}
OPENROUTER_REASONING = {"effort": "low", "exclude": True}
OPENROUTER_REASONING_TOKENS = 3000   # reasoning counts toward max_tokens; the answer still gets num_predict
# =================================================================================

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
USE_OPENROUTER = "/" in MODEL
CSV_DELIMITER = ";"   # semicolon opens correctly in Finnish-locale Excel
BASE = Path(__file__).resolve().parent
RESULTS_DIR = BASE / "results" / EXPERIMENT
RESULTS_FILE = RESULTS_DIR / "results.jsonl"

NUM_RE = re.compile(r"\d+(?:[.,]\d+)?")
LEVEL_CODE_RE = re.compile(r"\b[ABC][12]\b")   # "B1-tasolle" in a preamble is not a figure from the text
PREAMBLE_RE = re.compile(r"^(tässä|seuraavassa|muokattu|mukautettu|teksti taitotasolle|taitotaso)", re.I)
# Sections the model appends after the text: a short heading line ("Muutokset:") or list items
# ("- ...", "* ...", "1. ..."). Dialogue dashes in stories are "–", so they don't match.
EXTRA_SECTION_RE = re.compile(r"^[#*\s]*(?:\S+(?:\s+\S+){0,3}:[*\s]*|[-*•]\s.*|\d+\.\s.*)$", re.M)
# ...or a plain last paragraph commenting on the rewrite ("Tässä tekstissä on käytetty...")
META_END_RE = re.compile(r"^(tässä tekstissä|tekstissä|teksti on|käytin|muutin)", re.I)


def read(path):
    return path.read_text(encoding="utf-8").strip()


def load_texts():
    texts = {p.stem: read(p) for p in sorted((BASE / "texts").glob("*.txt"))}
    if not texts:
        raise SystemExit("No .txt files found in texts/")
    return texts


def build_prompt(version, level, text):
    system = read(BASE / "prompts" / version / "system.txt")
    user_tmpl = read(BASE / "prompts" / version / "user.txt")
    # A version with its own levels/ folder uses it; older versions use the shared prompts/levels/
    level_dir = BASE / "prompts" / version / "levels"
    if not level_dir.is_dir():
        level_dir = BASE / "prompts" / "levels"
    level_spec = read(level_dir / f"{level}.txt")
    # TEXT is replaced last so braces inside the source text are never touched
    user = user_tmpl.replace("{LEVEL_SPEC}", level_spec).replace("{LEVEL}", level).replace("{TEXT}", text)
    return system, user


def build_runs(texts):
    runs = []
    for (name, text), pv, level, temp, rp, seed in itertools.product(
            texts.items(), PROMPT_VERSIONS, LEVELS, TEMPERATURES, REPEAT_PENALTIES, SEEDS):
        system, user = build_prompt(pv, level, text)
        # The hash changes if the prompt, text, model or fixed options change,
        # so edited prompts are re-run instead of silently reusing old results.
        h = hashlib.sha1(json.dumps([MODEL, FIXED_OPTIONS, system, user]).encode()).hexdigest()[:8]
        runs.append({
            "run_id": f"{name}|{pv}|{level}|t{temp}|rp{rp}|s{seed}|{h}",
            "text_name": name, "prompt_version": pv, "level": level,
            "temperature": temp, "repeat_penalty": rp, "seed": seed,
            "_system": system, "_user": user, "_source": text,
        })
    return runs


def load_records():
    if not RESULTS_FILE.exists():
        return []
    with open(RESULTS_FILE, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def call_ollama(system, user, options):
    # /api/generate still applies the model's chat template (raw=False), with
    # `system` replacing the Modelfile's system prompt and `prompt` as the user turn.
    payload = {
        "model": MODEL, "stream": False, "think": False, "keep_alive": "30m", "options": options,
        "system": system, "prompt": user,
    }
    r = requests.post(OLLAMA_URL, json=payload, timeout=1800)
    if not r.ok:   # Ollama's body says why, e.g. "model 'poro2' not found"
        raise requests.HTTPError(f"{r.status_code} {r.text.strip()}", response=r)
    return r.json()


def call_openrouter(system, user, options):
    """Same prompt and sampling settings through OpenRouter, returned in Ollama's response shape."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not set in this shell.")
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": user}]
    payload = {
        "model": MODEL, "messages": messages, "reasoning": OPENROUTER_REASONING, "provider": OPENROUTER_PROVIDER,
        "temperature": options.get("temperature"), "repetition_penalty": options.get("repeat_penalty"),
        "seed": options.get("seed"), "max_tokens": options.get("num_predict"),
    }
    if OPENROUTER_REASONING.get("enabled") is not False:
        payload["max_tokens"] += OPENROUTER_REASONING_TOKENS
    t0 = time.time()
    r = requests.post(OPENROUTER_URL, json=payload, headers={"Authorization": f"Bearer {key}"}, timeout=600)
    data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    if not r.ok or "error" in data:   # e.g. 429 when the free daily limit is used up
        raise requests.HTTPError(f"{r.status_code} {data.get('error') or r.text.strip()}", response=r)
    choice, usage = data["choices"][0], data.get("usage", {})
    return {
        "response": choice["message"].get("content") or "",
        "prompt_eval_count": usage.get("prompt_tokens", 0), "eval_count": usage.get("completion_tokens", 0),
        "eval_duration": (time.time() - t0) * 1e9,   # wall time incl. network and queueing, so tok/s is a lower bound
        "done_reason": choice.get("finish_reason"),  # "stop" / "length", same values as Ollama
        "provider": data.get("provider"),            # free models may be served by different providers
        "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens", 0),  # incl. in eval_count
    }


def call_model(system, user, options):
    return call_openrouter(system, user, options) if USE_OPENROUTER else call_ollama(system, user, options)


def backend_error(e):
    if USE_OPENROUTER:
        return f"OpenRouter request failed: {e}"
    return f"Cannot reach Ollama at {OLLAMA_URL}. Is it running and is the model pulled?\n{e}"


def auto_metrics(source, output):
    """Cheap sanity checks. They flag outputs for a closer look; they are not quality scores."""
    nums = lambda s: set(NUM_RE.findall(LEVEL_CODE_RE.sub("", s)))
    src_nums, out_nums = nums(source), nums(output)
    words = output.split()
    sentences = [s for s in re.split(r"[.!?]+(?:\s+|$)|\n+", output.strip()) if s.strip()]
    return {
        "missing_numbers": sorted(src_nums - out_nums),
        "new_numbers": sorted(out_nums - src_nums),   # possible hallucinated figures
        "words": len(words),
        "word_ratio": round(len(words) / max(1, len(source.split())), 2),
        "avg_sentence_words": round(len(words) / max(1, len(sentences)), 1),
        "preamble": bool(PREAMBLE_RE.match(output.strip())),
        "extra_section": bool(EXTRA_SECTION_RE.search(output)
                              or META_END_RE.match(output.strip().split("\n")[-1].strip())),
    }


def make_flags(resp, m):
    p_tok, o_tok = resp.get("prompt_eval_count", 0), resp.get("eval_count", 0)
    flags = []
    if resp.get("done_reason") == "length":
        flags.append("CUT_OFF")          # hit num_predict before finishing
    if p_tok + o_tok >= FIXED_OPTIONS["num_ctx"] - 32:
        flags.append("CONTEXT_FULL")     # heuristic; also check Ollama's server log
    if m["preamble"]:
        flags.append("PREAMBLE")
    if m["extra_section"]:
        flags.append("EXTRA_SECTION")
    if m["missing_numbers"]:
        flags.append("MISSING_NUMBERS")
    if m["new_numbers"]:
        flags.append("NEW_NUMBERS")
    return flags


def cmd_try(args):
    """One generation printed to the screen; nothing is written to results/."""
    texts = load_texts()
    name = args.text or next(iter(texts))
    if name not in texts:
        raise SystemExit(f"Unknown text {name!r}. Available: {', '.join(texts)}")
    system, user = build_prompt(args.prompt, args.level, texts[name])
    options = {**FIXED_OPTIONS, "temperature": args.temperature,
               "repeat_penalty": args.repeat_penalty, "seed": args.seed}

    print(f"===== PROMPT ({name} | {args.prompt} | {args.level} | {options})")
    if system:
        print(f"[system]\n{system}\n[user]")
    print(user)
    t0 = time.time()
    try:
        resp = call_model(system, user, options)
    except requests.RequestException as e:
        raise SystemExit(backend_error(e))
    secs = time.time() - t0
    output = resp["response"].strip()
    m = auto_metrics(texts[name], output)
    gen_secs = resp.get("eval_duration", 0) / 1e9

    print(f"\n===== OUTPUT\n{output}\n\n===== STATS")
    print(f"total {secs:.1f}s (model load {resp.get('load_duration', 0) / 1e9:.1f}s)  "
          f"prompt {resp.get('prompt_eval_count', 0)} tok  output {resp.get('eval_count', 0)} tok  "
          f"{resp.get('eval_count', 0) / gen_secs if gen_secs else 0:.1f} tok/s  "
          f"done_reason={resp.get('done_reason')}" + (f"  provider={resp['provider']}" if resp.get("provider") else "")
          + (f"  reasoning {resp['reasoning_tokens']} tok" if resp.get("reasoning_tokens") else ""))
    print(f"flags: {' '.join(make_flags(resp, m)) or 'ok'}")
    print(f"metrics: {m}")


def cmd_run(args):
    runs = build_runs(load_texts())
    done = {r["run_id"] for r in load_records()}
    todo = [r for r in runs if r["run_id"] not in done]
    print(f"Grid: {len(runs)} runs | already done: {len(runs) - len(todo)} | to run: {len(todo)}")
    print(f"Rough estimate at 60 s/run: {len(todo) / 60:.1f} h")
    if args.dry_run or not todo:
        return

    if not USE_OPENROUTER:   # a hosted model needs no loading, and a warm-up would use up a free request
        print("Loading model (warm-up)...")
        try:
            call_ollama("", "Hei", {**FIXED_OPTIONS, "num_predict": 1})
        except requests.RequestException as e:
            raise SystemExit(backend_error(e))

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    durations = []
    with open(RESULTS_FILE, "a", encoding="utf-8") as f:
        for i, run in enumerate(todo, 1):
            options = {**FIXED_OPTIONS, "temperature": run["temperature"],
                       "repeat_penalty": run["repeat_penalty"], "seed": run["seed"]}
            t0 = time.time()
            try:
                resp = call_model(run["_system"], run["_user"], options)
            except requests.RequestException as e:
                print(f"[{i}/{len(todo)}] ERROR {run['run_id']}: {e}")
                if USE_OPENROUTER:   # don't spend the free daily request limit on repeated failures
                    raise SystemExit("Stopped. Run again later; finished runs are skipped.")
                continue
            secs = time.time() - t0
            output = resp["response"].strip()
            p_tok, o_tok = resp.get("prompt_eval_count", 0), resp.get("eval_count", 0)
            gen_secs = resp.get("eval_duration", 0) / 1e9
            m = auto_metrics(run["_source"], output)
            flags = make_flags(resp, m)

            record = {k: v for k, v in run.items() if not k.startswith("_")}
            record.update({
                "model": MODEL, "options": options, "output": output,
                "prompt_tokens": p_tok, "output_tokens": o_tok, "seconds": round(secs, 1),
                "tokens_per_s": round(o_tok / gen_secs, 2) if gen_secs else None,
                "flags": flags, **m, "timestamp": datetime.now().isoformat(timespec="seconds"),
            })
            if resp.get("provider"):
                record["provider"] = resp["provider"]
            if resp.get("reasoning_tokens"):
                record["reasoning_tokens"] = resp["reasoning_tokens"]
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            f.flush()

            durations.append(secs)
            eta_min = statistics.mean(durations) * (len(todo) - i) / 60
            print(f"[{i}/{len(todo)}] {run['run_id']}  {secs:.0f}s  "
                  f"{record['tokens_per_s']} tok/s  {' '.join(flags) or 'ok'}  (ETA {eta_min:.0f} min)")


def cmd_summary(args):
    records = load_records()
    if not records:
        raise SystemExit("No results yet.")
    groups = defaultdict(list)
    for r in records:
        groups[(r["prompt_version"], r["level"], r["temperature"], r["repeat_penalty"])].append(r)

    head = f"{'prompt':<7}{'lvl':<5}{'temp':<6}{'rep':<6}{'n':>4}{'sec':>7}{'tok/s':>7}" \
           f"{'w_ratio':>9}{'sent_w':>8}{'miss#':>7}{'new#':>6}{'pream':>7}{'extra':>7}{'cut':>5}"
    print(head)
    print("-" * len(head))
    for key in sorted(groups):
        g = groups[key]
        mean = lambda field: statistics.mean(x[field] for x in g if x[field] is not None)
        share = lambda flag: sum(flag in x["flags"] for x in g)
        print(f"{key[0]:<7}{key[1]:<5}{key[2]:<6}{key[3]:<6}{len(g):>4}{mean('seconds'):>7.0f}"
              f"{mean('tokens_per_s'):>7.1f}{mean('word_ratio'):>9.2f}{mean('avg_sentence_words'):>8.1f}"
              f"{share('MISSING_NUMBERS'):>7}{share('NEW_NUMBERS'):>6}{share('PREAMBLE'):>7}"
              f"{share('EXTRA_SECTION'):>7}{share('CUT_OFF'):>5}")
    print("\nmiss#/new#/pream/extra/cut = number of outputs with that flag in the group.")


def cmd_export(args):
    records = load_records()
    if not records:
        raise SystemExit("No results yet.")
    by_text = defaultdict(list)
    for r in records:
        by_text[r["text_name"]].append(r)

    # Grouped by source text (raters read each source once), shuffled within it (blind order).
    rng = random.Random(12345)
    rating_rows, key_rows, n = [], [], 0
    for name in sorted(by_text):
        items = by_text[name][:]
        rng.shuffle(items)
        for r in items:
            n += 1
            item = f"R{n:03d}"
            rating_rows.append({
                "item_id": item, "source_file": f"texts/{name}.txt", "target_level": r["level"],
                "output": r["output"], "omissions": "", "additions": "", "distortions": "",
                "grammar_errors": "", "naturalness_1to3": "", "level_fit(hard/ok/easy)": "", "comments": "",
            })
            key_rows.append({
                "item_id": item, "run_id": r["run_id"], "prompt_version": r["prompt_version"],
                "level": r["level"], "temperature": r["temperature"], "repeat_penalty": r["repeat_penalty"],
                "seed": r["seed"], "flags": " ".join(r["flags"]),
                "missing_numbers": " ".join(r["missing_numbers"]), "new_numbers": " ".join(r["new_numbers"]),
                "word_ratio": r["word_ratio"], "avg_sentence_words": r["avg_sentence_words"],
                "seconds": r["seconds"], "tokens_per_s": r["tokens_per_s"],
            })

    sheet, key = f"rating_sheet_{EXPERIMENT}.csv", f"key_{EXPERIMENT}_DO_NOT_SHOW_RATERS.csv"
    for fname, rows in [(sheet, rating_rows), (key, key_rows)]:
        with open(RESULTS_DIR / fname, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=CSV_DELIMITER)
            w.writeheader()
            w.writerows(rows)
    print(f"Wrote {n} items to {RESULTS_DIR}/{sheet} and {key}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("--dry-run", action="store_true")
    p_try = sub.add_parser("try", help="single generation, printed only (defaults: first value of each config list)")
    p_try.add_argument("--text", help="file stem under texts/ (default: first file)")
    p_try.add_argument("--prompt", default=PROMPT_VERSIONS[0])
    p_try.add_argument("--level", default=LEVELS[0])
    p_try.add_argument("--temperature", type=float, default=TEMPERATURES[0])
    p_try.add_argument("--repeat-penalty", type=float, default=REPEAT_PENALTIES[0])
    p_try.add_argument("--seed", type=int, default=SEEDS[0])
    sub.add_parser("summary")
    sub.add_parser("export")
    args = parser.parse_args()
    {"run": cmd_run, "try": cmd_try, "summary": cmd_summary, "export": cmd_export}[args.cmd](args)
