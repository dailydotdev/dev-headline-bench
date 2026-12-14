"""Roll several runs of each setup into one leaderboard row.

    python3 -m bench.leaderboard --key key.csv --runs 'preds/*-run*.csv' [--key key2.csv --runs '...']
        [--exclude-series] [--markdown out.md]

Files are grouped by setup name: everything before `-runN` in the file name. Several --key/--runs
pairs can be given (one per pair set); a setup's runs are matched across sets by run number, so
run 1 on set one and run 1 on set two are scored as one run over both sets.

Per setup: mean accuracy over runs with a cluster bootstrap 95% interval (clusters: tag and week),
lowest and highest run, the accuracy of the majority vote across runs, and consistency (share of pairs on which
every run gave the same answer).
"""
import argparse
import glob
import re
from collections import defaultdict
from pathlib import Path

from bench import baselines
from bench.pairs import load_pairs, load_predictions
from bench.score import cluster_bootstrap, filter_pairs, pct

RUN = re.compile(r"^(?P<setup>.+)-run(?P<run>\d+)$")


def collect(pattern):
    runs = defaultdict(dict)
    for path in sorted(glob.glob(pattern)):
        m = RUN.match(Path(path).stem)
        if m:
            runs[m["setup"]][int(m["run"])] = load_predictions(path)
    return runs


def rows_for(pairs, runs_by_setup):
    rows = []
    clusters = [f"{p.tag}|{p.week}" for p in pairs]
    for setup, runs in runs_by_setup.items():
        accs = []
        for preds in runs.values():
            accs.append(sum(preds.get(p.pair_id) == p.winner for p in pairs) / len(pairs))
        votes, per_pair, same = [], [], 0
        for p in pairs:
            answers = [preds.get(p.pair_id, "") for preds in runs.values()]
            a, b = answers.count("A"), answers.count("B")
            votes.append(int(("A" if a > b else "B" if b > a else "") == p.winner))
            per_pair.append(answers.count(p.winner) / len(answers))
            same += len(set(answers)) == 1
        lo, hi = cluster_bootstrap(per_pair, clusters)
        rows.append({
            "setup": setup, "runs": len(runs), "mean": sum(accs) / len(accs),
            "min": min(accs), "max": max(accs), "vote": sum(votes) / len(votes),
            "ci": (lo, hi), "consistency": same / len(pairs),
        })
    for name, fn in (("baseline:shorter-title", baselines.shorter_title), ("baseline:rule-score", baselines.rule_score)):
        res = [int(fn(p) == p.winner) for p in pairs]
        acc = sum(res) / len(res)
        rows.append({"setup": name, "runs": 1, "mean": acc, "min": acc, "max": acc, "vote": acc,
                     "ci": cluster_bootstrap(res, clusters), "consistency": 1.0})
    return sorted(rows, key=lambda r: -r["mean"])


def merge_sets(sets):
    """sets: list of (pairs, runs_by_setup). Returns one pair list and runs keyed by setup and run number."""
    pairs, merged = [], defaultdict(lambda: defaultdict(dict))
    for set_pairs, runs_by_setup in sets:
        pairs.extend(set_pairs)
        for setup, runs in runs_by_setup.items():
            for n, preds in runs.items():
                merged[setup][n].update(preds)
    complete = len(sets)
    counts = defaultdict(lambda: defaultdict(int))
    for _, runs_by_setup in sets:
        for setup, runs in runs_by_setup.items():
            for n in runs:
                counts[setup][n] += 1
    out = {}
    for setup, runs in merged.items():
        kept = {n: p for n, p in runs.items() if counts[setup][n] == complete}
        if kept:
            out[setup] = kept
    return pairs, out


def markdown(rows, n_pairs):
    lines = [
        f"Pairs: {n_pairs}. Coin flip: 50%.",
        "",
        "| # | Setup | Runs | Mean accuracy | 95% CI of the mean (cluster bootstrap) | Run range | Majority vote | Consistency |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows, 1):
        lines.append(
            f"| {i} | {r['setup']} | {r['runs']} | {pct(r['mean'])} | {pct(r['ci'][0])} to {pct(r['ci'][1])} | "
            f"{pct(r['min'])} to {pct(r['max'])} | {pct(r['vote'])} | {pct(r['consistency'])} |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", action="append", required=True)
    ap.add_argument("--runs", action="append", required=True, help="glob of <setup>-runN.csv files")
    ap.add_argument("--min-ratio", type=float, default=0.0)
    ap.add_argument("--exclude-series", action="store_true")
    ap.add_argument("--markdown")
    a = ap.parse_args(argv)
    if len(a.key) != len(a.runs):
        ap.error("give one --runs per --key")
    sets = [(filter_pairs(load_pairs(k), a.min_ratio, a.exclude_series), collect(r)) for k, r in zip(a.key, a.runs)]
    pairs, runs = merge_sets(sets)
    text = markdown(rows_for(pairs, runs), len(pairs))
    print(text)
    if a.markdown:
        Path(a.markdown).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
