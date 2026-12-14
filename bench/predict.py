"""Ask a model which article developers clicked more, at one level of the context ladder.

Levels (what the model sees for each article):
    title          title only
    title_source   title and source name
    card           title, source and cover image (needs a_image/b_image columns; vision models only)
    article        title, source and the article text (needs a_text/b_text columns)

    python3 -m bench.predict --blind blind.csv --level title --provider anthropic \
        --model claude-opus-5-5 --out preds/opus-title.csv
    python3 -m bench.predict --blind blind.csv --level title --provider export --out prompts.jsonl

Providers: anthropic (ANTHROPIC_API_KEY), openai (OPENAI_API_KEY), openrouter (OPENROUTER_API_KEY, or
an Authorization header your proxy adds; any model id from openrouter.ai/models, reasoning effort
via --effort, spend logged per call in <out>.cost.jsonl), export (writes one prompt
per line so any agent or chat setup can answer them; answers go into a pair_id,pred CSV).
One pair per request, so a model can't learn from the other pairs in the set.
Only the blind file is read: it never contains winners.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench.pairs import load_pairs, write_predictions

LEVELS = ["title", "title_source", "card", "article"]
PROMPT = (Path(__file__).resolve().parent.parent / "prompts" / "predict-v1.md").read_text(encoding="utf-8")
MAX_ARTICLE_CHARS = 6000


def describe(pair, side, level):
    lines = [f"{side}: {pair.title(side)}"]
    if level != "title" and pair.source(side):
        lines.append(f"   Source: {pair.source(side)}")
    if level == "article":
        text = pair.extra.get(f"{side.lower()}_text", "")
        if text:
            lines.append(f"   Article:\n{text[:MAX_ARTICLE_CHARS]}")
    return "\n".join(lines)


def build_prompt(pair, level, prompt=None):
    if level not in LEVELS:
        raise ValueError(f"unknown level {level}")
    articles = "\n\n".join(describe(pair, s, level) for s in ("A", "B"))
    return (prompt or PROMPT).replace("{articles}", articles)


def images(pair, level):
    if level != "card":
        return []
    return [(s, pair.extra.get(f"{s.lower()}_image", "")) for s in ("A", "B") if pair.extra.get(f"{s.lower()}_image")]


def parse_answer(text):
    m = re.search(r"\b([AB])\b", (text or "").strip().upper())
    return m.group(1) if m else ""


def _post(url, headers, body, retries=4):
    data = json.dumps(body).encode()
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt * 2)


def ask_anthropic(model, prompt, imgs):
    content = []
    for side, url in imgs:
        content.append({"type": "text", "text": f"Cover image of {side}:"})
        content.append({"type": "image", "source": {"type": "url", "url": url}})
    content.append({"type": "text", "text": prompt})
    out = _post("https://api.anthropic.com/v1/messages", {
        "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }, {"model": model, "max_tokens": 16, "messages": [{"role": "user", "content": content}]})
    return "".join(b.get("text", "") for b in out.get("content", []))


def ask_openai(model, prompt, imgs):
    content = []
    for side, url in imgs:
        content.append({"type": "text", "text": f"Cover image of {side}:"})
        content.append({"type": "image_url", "image_url": {"url": url}})
    content.append({"type": "text", "text": prompt})
    out = _post("https://api.openai.com/v1/chat/completions", {
        "authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
        "content-type": "application/json",
    }, {"model": model, "max_completion_tokens": 16, "messages": [{"role": "user", "content": content}]})
    return out["choices"][0]["message"]["content"]


COST_LOG = []


def ask_openrouter(model, prompt, imgs, effort="low"):
    content = []
    for side, url in imgs:
        content.append({"type": "text", "text": f"Cover image of {side}:"})
        content.append({"type": "image_url", "image_url": {"url": url}})
    content.append({"type": "text", "text": prompt})
    headers = {"content-type": "application/json"}
    if os.environ.get("OPENROUTER_API_KEY"):
        headers["authorization"] = f"Bearer {os.environ['OPENROUTER_API_KEY']}"
    body = {"model": model, "max_tokens": 4000, "usage": {"include": True},
            "messages": [{"role": "user", "content": content}]}
    if effort != "none":
        body["reasoning"] = {"effort": effort, "exclude": True}
    out = _post("https://openrouter.ai/api/v1/chat/completions", headers, body)
    usage = out.get("usage", {})
    COST_LOG.append({"cost": usage.get("cost", 0), "prompt_tokens": usage.get("prompt_tokens"),
                     "completion_tokens": usage.get("completion_tokens")})
    return out["choices"][0]["message"].get("content") or ""


PROVIDERS = {"anthropic": ask_anthropic, "openai": ask_openai, "openrouter": ask_openrouter}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blind", required=True)
    ap.add_argument("--level", choices=LEVELS, default="title")
    ap.add_argument("--provider", choices=sorted(PROVIDERS) + ["export"], required=True)
    ap.add_argument("--model", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--effort", default="low", help="openrouter reasoning effort: none, minimal, low, medium, high")
    ap.add_argument("--limit", type=int, default=0, help="only the first N pairs (for pricing a test batch)")
    ap.add_argument("--prompt", default="", help="prompt file with an {articles} slot (default prompts/predict-v1.md)")
    a = ap.parse_args(argv)

    pairs = load_pairs(a.blind)
    prompt = Path(a.prompt).read_text(encoding="utf-8") if a.prompt else None
    if a.limit:
        pairs = pairs[:a.limit]
    if a.provider == "export":
        with open(a.out, "w", encoding="utf-8") as f:
            for p in pairs:
                f.write(json.dumps({"pair_id": p.pair_id, "prompt": build_prompt(p, a.level, prompt),
                                    "images": dict(images(p, a.level))}) + "\n")
        print(f"wrote {len(pairs)} prompts to {a.out}")
        return

    ask = PROVIDERS[a.provider]
    if a.provider == "openrouter":
        ask = lambda m, pr, im: ask_openrouter(m, pr, im, a.effort)  # noqa: E731

    def one(p):
        try:
            return p.pair_id, parse_answer(ask(a.model, build_prompt(p, a.level, prompt), images(p, a.level)))
        except Exception as e:  # keep going; the pair is reported as missing
            print(f"{p.pair_id}: {e}", file=sys.stderr)
            return p.pair_id, ""

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        preds = {pid: side for pid, side in ex.map(one, pairs) if side}
    write_predictions(preds, a.out)
    print(f"{len(preds)} of {len(pairs)} answered -> {a.out}")
    if COST_LOG:
        with open(a.out + ".cost.jsonl", "w", encoding="utf-8") as f:
            for row in COST_LOG:
                f.write(json.dumps(row) + "\n")
        total = sum(r["cost"] or 0 for r in COST_LOG)
        print(f"spend ${total:.4f} over {len(COST_LOG)} calls (${total / len(COST_LOG):.5f} per call)")


if __name__ == "__main__":
    main()
