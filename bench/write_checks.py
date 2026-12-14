"""Track 2 (Write) checks that need no judge model.

    python3 -m bench.write_checks --outputs outputs.csv --out checks.csv
        outputs.csv: run_id,setup,article_id,title,source_text,specifics
        (specifics: the author interview's first-hand details, separated by |)

Per output: length, invented numbers (in the title but not in the source), AI-writing tells,
oversell markers, and how many of the author's specifics survive.

Not here, by design: the feed's own limited-reach scores (AI-written, promotional, oversold
title) and the clickbait / title-content alignment scores come from daily.dev's content quality
models. Smith or the content team scores the outputs and returns a CSV with
run_id,ai_written,promotional,oversold_title,clickbait,alignment; `merge_feed_scores` joins it.
An AI-written score over 0.75 means the feed would cut the post from the main feed.
"""
import argparse
import csv
import re

AI_TELLS = [
    "unlock", "unleash", "seamless", "seamlessly", "game-changer", "game changer", "revolutionize",
    "supercharge", "elevate", "dive into", "deep dive", "delve", "harness", "empower", "the ultimate",
    "everything you need to know", "in today's", "ever-evolving", "landscape", "navigating",
    "robust", "cutting-edge", "next-level", "a new era", "here's why", "here's how",
]
OVERSELL = [
    "you won't believe", "changes everything", "this changes", "secret", "nobody tells you",
    "mind-blowing", "insane", "shocking", "killer", "must-know", "never again", "10x", "100x",
]
AI_WRITTEN_FEED_CUTOFF = 0.75
_NUM = re.compile(r"\d+(?:[.,]\d+)?")


def _has(text, phrase):
    return re.search(r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])", text) is not None


def check(title, source_text="", specifics=()):
    t = title.strip()
    low = t.lower()
    src = (source_text or "").lower()
    numbers = _NUM.findall(t)
    invented = [n for n in numbers if n not in src] if source_text else []
    kept = [s for s in specifics if s and s.lower() in low]
    return {
        "length": len(t),
        "under_60": len(t) < 60,
        "invented_numbers": invented,
        "ai_tells": [p for p in AI_TELLS if _has(low, p)],
        "oversell": [p for p in OVERSELL if _has(low, p)],
        "question": "?" in t,
        "colon": ":" in t,
        "specifics_kept": len(kept),
        "specifics_total": len([s for s in specifics if s]),
    }


def merge_feed_scores(rows, scores_path):
    with open(scores_path, newline="", encoding="utf-8") as f:
        scores = {r["run_id"]: r for r in csv.DictReader(f)}
    for r in rows:
        s = scores.get(r["run_id"], {})
        for k in ("ai_written", "promotional", "oversold_title", "clickbait", "alignment"):
            r[k] = s.get(k, "")
        try:
            r["feed_would_limit"] = float(s.get("ai_written", "") or 0) > AI_WRITTEN_FEED_CUTOFF
        except ValueError:
            r["feed_would_limit"] = ""
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--outputs", required=True)
    ap.add_argument("--feed-scores")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.outputs, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        c = check(r["title"], r.get("source_text", ""), [s.strip() for s in (r.get("specifics") or "").split("|")])
        out.append({
            "run_id": r["run_id"], "setup": r.get("setup", ""), "article_id": r.get("article_id", ""),
            "title": r["title"], "length": c["length"], "under_60": c["under_60"],
            "invented_numbers": " ".join(c["invented_numbers"]), "ai_tells": "|".join(c["ai_tells"]),
            "oversell": "|".join(c["oversell"]), "specifics_kept": c["specifics_kept"],
            "specifics_total": c["specifics_total"],
        })
    if a.feed_scores:
        out = merge_feed_scores(out, a.feed_scores)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()) if out else ["run_id"])
        w.writeheader()
        w.writerows(out)
    print(f"checked {len(out)} outputs -> {a.out}")


if __name__ == "__main__":
    main()
