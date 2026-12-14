"""Rule baselines: the floor every model has to beat.

Pilot (2026-12-13, 300 pairs): shorter title 56.3%, fitted rule score 55.7%,
Claude Opus 5.5 titles-only 57.0%.
"""
import math
import re

FEATURES = ["numbered_list", "under_60", "first_person", "ends_bracket", "colon", "question", "digit"]

# Log-odds weights from the 2025-12 to 2026-11 pair pull (win rate when only one title has the feature).
PILOT_WEIGHTS = {
    "numbered_list": 1.19,
    "under_60": 0.46,
    "first_person": 0.19,
    "ends_bracket": -0.13,
    "colon": -0.43,
    "question": -0.51,
    "digit": 0.0,
}

_FIRST_PERSON = re.compile(r"\b(i|we|my|our)\b", re.IGNORECASE)


def features(title):
    t = title.strip()
    return {
        "numbered_list": 1.0 if re.match(r"^\d", t) else 0.0,
        "under_60": 1.0 if len(t) < 60 else 0.0,
        "first_person": 1.0 if _FIRST_PERSON.search(t) else 0.0,
        "ends_bracket": 1.0 if t.endswith((")", "]")) else 0.0,
        "colon": 1.0 if ":" in t else 0.0,
        "question": 1.0 if "?" in t else 0.0,
        "digit": 1.0 if re.search(r"\d", t) else 0.0,
    }


def score(title, weights=PILOT_WEIGHTS):
    f = features(title)
    return sum(weights.get(k, 0.0) * v for k, v in f.items())


def shorter_title(pair):
    if len(pair.a_title.strip()) == len(pair.b_title.strip()):
        return "A"
    return "A" if len(pair.a_title.strip()) < len(pair.b_title.strip()) else "B"


def rule_score(pair, weights=PILOT_WEIGHTS):
    sa, sb = score(pair.a_title, weights), score(pair.b_title, weights)
    if abs(sa - sb) < 1e-9:
        return shorter_title(pair)
    return "A" if sa > sb else "B"


def fit_weights(train_pairs, epochs=400, lr=0.1, l2=0.01):
    """Logistic regression on feature differences (A minus B), no intercept, so A/B order can't matter."""
    w = {k: 0.0 for k in FEATURES}
    data = []
    for p in train_pairs:
        if p.winner not in ("A", "B"):
            continue
        fa, fb = features(p.a_title), features(p.b_title)
        x = {k: fa[k] - fb[k] for k in FEATURES}
        data.append((x, 1.0 if p.winner == "A" else 0.0))
    if not data:
        return w
    for _ in range(epochs):
        grad = {k: 0.0 for k in FEATURES}
        for x, y in data:
            z = sum(w[k] * x[k] for k in FEATURES)
            pr = 1.0 / (1.0 + math.exp(-max(min(z, 30), -30)))
            for k in FEATURES:
                grad[k] += (pr - y) * x[k]
        for k in FEATURES:
            w[k] -= lr * (grad[k] / len(data) + l2 * w[k])
    return w


BASELINES = {
    "shorter-title": shorter_title,
    "rule-score": rule_score,
}
