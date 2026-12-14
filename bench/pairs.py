"""Pair files.

Key file (has outcomes, never shown to a model):
    pair_id,tag,week,a_id,a_title,a_source,b_id,b_title,b_source,winner,ratio,
    series,senior_winner,junior_winner,europe_winner,asia_winner
Blind file: the same columns up to b_source.
Predictions file: pair_id,pred  (pred is A or B; optional confidence column).

`winner` and the *_winner columns are A or B in the blind file's order.
Segment winners are blank when the pair doesn't qualify in that segment.
"""
import csv
from dataclasses import dataclass, field

BLIND_COLUMNS = ["pair_id", "tag", "week", "a_id", "a_title", "a_source", "b_id", "b_title", "b_source"]
KEY_COLUMNS = BLIND_COLUMNS + ["winner", "ratio", "series", "senior_winner", "junior_winner", "europe_winner", "asia_winner"]
SEGMENTS = ["senior", "junior", "europe", "asia"]
# The public pairs file carries a CTR-gap bucket instead of the ratio; scoring uses the bucket's floor.
GAP_FLOOR = {"1.5-2x": 1.5, "2-3x": 2.0, "3x+": 3.0}


@dataclass
class Pair:
    pair_id: str
    tag: str
    week: str
    a_title: str
    b_title: str
    a_source: str = ""
    b_source: str = ""
    a_id: str = ""
    b_id: str = ""
    winner: str = ""
    ratio: float = 0.0
    series: bool = False
    segment_winners: dict = field(default_factory=dict)
    extra: dict = field(default_factory=dict)  # optional columns: a_image, b_image, a_text, b_text

    def title(self, side):
        return self.a_title if side == "A" else self.b_title

    def source(self, side):
        return self.a_source if side == "A" else self.b_source


def _side(value):
    value = (value or "").strip().upper()
    return value if value in ("A", "B") else ""


def load_pairs(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    pairs = []
    for r in rows:
        pairs.append(Pair(
            pair_id=r["pair_id"].strip(),
            tag=r.get("tag", ""),
            week=r.get("week", ""),
            a_title=r["a_title"],
            b_title=r["b_title"],
            a_source=r.get("a_source", "") or "",
            b_source=r.get("b_source", "") or "",
            a_id=r.get("a_id", "") or "",
            b_id=r.get("b_id", "") or "",
            winner=_side(r.get("winner")),
            ratio=float(r["ratio"]) if r.get("ratio") else GAP_FLOOR.get(r.get("ctr_gap", ""), 0.0),
            series=(r.get("series", "") or "").strip().lower() in ("1", "true", "yes"),
            segment_winners={s: _side(r.get(f"{s}_winner")) for s in SEGMENTS if _side(r.get(f"{s}_winner"))},
            extra={k: v for k, v in r.items() if k not in KEY_COLUMNS and v},
        ))
    return pairs


def write_blind(pairs, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(BLIND_COLUMNS)
        for p in pairs:
            w.writerow([p.pair_id, p.tag, p.week, p.a_id, p.a_title, p.a_source, p.b_id, p.b_title, p.b_source])


def load_predictions(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    preds = {}
    for r in rows:
        side = _side(r.get("pred"))
        if side:
            preds[r["pair_id"].strip()] = side
    return preds


def write_predictions(preds, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pair_id", "pred"])
        for pair_id, side in preds.items():
            w.writerow([pair_id, side])
