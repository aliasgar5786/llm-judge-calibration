"""Agreement metrics for a judge against human labels. Labels: 'model_a', 'model_b', 'tie'."""
from __future__ import annotations

import collections
import math

LABELS = ["model_a", "model_b", "tie"]


def agreement(pred: dict, truth: dict) -> tuple[int, int]:
    ks = [k for k in truth if k in pred]
    return sum(pred[k] == truth[k] for k in ks), len(ks)


def cohen_kappa(pred: dict, truth: dict) -> float:
    ks = [k for k in truth if k in pred]
    n = len(ks)
    po = sum(pred[k] == truth[k] for k in ks) / n
    cp, ct = collections.Counter(pred[k] for k in ks), collections.Counter(truth[k] for k in ks)
    pe = sum(cp[l] * ct[l] for l in LABELS) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 0.0


def decisive(pred: dict, truth: dict) -> tuple[int, int]:
    """Where humans picked a winner: how often the judge picked the same winner."""
    ks = [k for k in truth if truth[k] != "tie" and k in pred]
    return sum(pred[k] == truth[k] for k in ks), len(ks)


def flipped(pred: dict, truth: dict) -> int:
    """Judge picked the opposite winner from the humans: the costly error."""
    return sum(1 for k in truth if k in pred and {pred[k], truth[k]} == {"model_a", "model_b"})


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def from_order(verdicts: dict, swapped: bool) -> dict:
    """Map '1'/'2'/'tie' verdicts on displayed answers back to model_a/model_b."""
    m = {"1": "model_b", "2": "model_a"} if swapped else {"1": "model_a", "2": "model_b"}
    return {k: m.get(str(v).strip().lower(), "tie") for k, v in verdicts.items()}


def debias(ab: dict, ba: dict) -> dict:
    """Ask twice with the answers swapped; keep the verdict only when both agree, else call it a tie."""
    return {k: ab[k] if ab[k] == ba.get(k) else "tie" for k in ab}


def position_consistency(ab: dict, ba: dict) -> tuple[int, int]:
    ks = [k for k in ab if k in ba]
    return sum(ab[k] == ba[k] for k in ks), len(ks)
