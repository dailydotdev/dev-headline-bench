"""Score prediction files against a key.

    python3 -m bench.score --key key.csv --pred opus=preds/opus.csv --pred sonnet=preds/sonnet.csv \
        [--baselines] [--min-ratio 2.0] [--exclude-series] [--markdown out.md]

Reports, per setup: accuracy with a Wilson 95% interval and a cluster bootstrap interval
(clusters are tag+week, because one article can sit in several pairs of the same week),
accuracy by CTR-gap bucket, per segment, and agreement with the rule-score baseline.
"""
import argparse
import math
import random
from collections import defaultdict

from bench import baselines
from bench.pairs import SEGMENTS, load_pairs, load_predictions

BUCKETS = [(1.5, 2.0, "1.5-2x"), (2.0, 3.0, "2-3x"), (3.0, float("inf"), "3x+")]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def cluster_bootstrap(results, clusters, iters=2000, seed=7):
    """results: list of 0/1; clusters: parallel list of cluster keys."""
    by = defaultdict(list)
    for r, c in zip(results, clusters):
        by[c].append(r)
    keys = list(by)
    if not keys:
        return (0.0, 0.0)
    rng = random.Random(seed)
    stats = []
    for _ in range(iters):
        k = n = 0
        for _ in keys:
            group = by[rng.choice(keys)]
            k += sum(group)
            n += len(group)
        stats.append(k / n)
    stats.sort()
    return (stats[int(0.025 * iters)], stats[int(0.975 * iters) - 1])


def evaluate(pairs, preds, rule_preds=None):
    scored = [p for p in pairs if p.pair_id in preds and p.winner]
    res = [1 if preds[p.pair_id] == p.winner else 0 for p in scored]
    clusters = [f"{p.tag}|{p.week}" if p.week else p.pair_id for p in scored]
    n, k = len(res), sum(res)
    out = {
        "n": n,
        "missing": len([p for p in pairs if p.pair_id not in preds]),
        "acc": k / n if n else 0.0,
        "wilson": wilson(k, n),
        "bootstrap": cluster_bootstrap(res, clusters),
        "buckets": {},
        "segments": {},
    }
    for lo, hi, name in BUCKETS:
        sub = [r for r, p in zip(res, scored) if lo <= p.ratio < hi]
        if sub:
            out["buckets"][name] = (sum(sub) / len(sub), len(sub))
    for s in SEGMENTS:
        sub = [1 if preds[p.pair_id] == p.segment_winners[s] else 0 for p in scored if s in p.segment_winners]
        if sub:
            out["segments"][s] = (sum(sub) / len(sub), len(sub))
    if rule_preds:
        agree = [r for r, p in zip(res, scored) if preds[p.pair_id] == rule_preds[p.pair_id]]
        differ = [r for r, p in zip(res, scored) if preds[p.pair_id] != rule_preds[p.pair_id]]
        out["agree_rule"] = (sum(agree) / len(agree) if agree else 0.0, len(agree))
        out["differ_rule"] = (sum(differ) / len(differ) if differ else 0.0, len(differ))
    return out


def filter_pairs(pairs, min_ratio=0.0, exclude_series=False):
    return [p for p in pairs if p.ratio >= min_ratio and not (exclude_series and p.series)]


def pct(x):
    return f"{100 * x:.1f}%"


def markdown(results, n_pairs):
    bucket_names = [b[2] for b in BUCKETS]
    lines = [
        f"Pairs scored: {n_pairs}. Coin flip: 50%.",
        "",
        "| Setup | Accuracy | 95% CI (Wilson) | 95% CI (cluster bootstrap) | " + " | ".join(bucket_names) + " | " + " | ".join(SEGMENTS) + " |",
        "|---|---|---|---|" + "---|" * (len(bucket_names) + len(SEGMENTS)),
    ]
    for name, r in sorted(results.items(), key=lambda kv: -kv[1]["acc"]):
        cells = [name, pct(r["acc"]), f"{pct(r['wilson'][0])} to {pct(r['wilson'][1])}",
                 f"{pct(r['bootstrap'][0])} to {pct(r['bootstrap'][1])}"]
        for b in bucket_names:
            cells.append(f"{pct(r['buckets'][b][0])} ({r['buckets'][b][1]})" if b in r["buckets"] else "")
        for s in SEGMENTS:
            cells.append(f"{pct(r['segments'][s][0])} ({r['segments'][s][1]})" if s in r["segments"] else "")
        lines.append("| " + " | ".join(cells) + " |")
    notes = [f"- {name}: agrees with the rule score on {r['agree_rule'][1]} pairs ({pct(r['agree_rule'][0])} right), differs on {r['differ_rule'][1]} ({pct(r['differ_rule'][0])} right)."
             for name, r in results.items() if "agree_rule" in r and not name.startswith("baseline:")]
    return "\n".join(lines + ([""] + notes if notes else []))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--pred", action="append", default=[], help="name=path")
    ap.add_argument("--baselines", action="store_true")
    ap.add_argument("--min-ratio", type=float, default=0.0)
    ap.add_argument("--exclude-series", action="store_true")
    ap.add_argument("--markdown")
    a = ap.parse_args(argv)

    pairs = filter_pairs(load_pairs(a.key), a.min_ratio, a.exclude_series)
    rule_preds = {p.pair_id: baselines.rule_score(p) for p in pairs}
    results = {}
    for spec in a.pred:
        name, path = spec.split("=", 1)
        results[name] = evaluate(pairs, load_predictions(path), rule_preds)
    if a.baselines:
        for name, fn in baselines.BASELINES.items():
            results[f"baseline:{name}"] = evaluate(pairs, {p.pair_id: fn(p) for p in pairs})
    md = markdown(results, len(pairs))
    print(md)
    if a.markdown:
        with open(a.markdown, "w", encoding="utf-8") as f:
            f.write(md + "\n")


if __name__ == "__main__":
    main()
