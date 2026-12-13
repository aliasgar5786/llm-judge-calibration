import json, pathlib
from judgecal.metrics import agreement, cohen_kappa, debias, decisive, flipped, from_order, position_consistency

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_order_mapping_and_debias():
    ab = from_order({"x": "1", "y": "2", "z": "tie"}, swapped=False)
    ba = from_order({"x": "2", "y": "2", "z": "tie"}, swapped=True)
    assert ab == {"x": "model_a", "y": "model_b", "z": "tie"}
    assert ba == {"x": "model_a", "y": "model_a", "z": "tie"}
    assert debias(ab, ba) == {"x": "model_a", "y": "tie", "z": "tie"}
    assert position_consistency(ab, ba) == (2, 3)


def test_kappa_and_counts():
    t = {"a": "model_a", "b": "model_b", "c": "tie", "d": "model_a"}
    assert cohen_kappa(t, t) == 1.0
    p = {"a": "model_b", "b": "model_b", "c": "tie", "d": "tie"}
    assert agreement(p, t) == (2, 4) and decisive(p, t) == (1, 3) and flipped(p, t) == 1


def test_sample_is_balanced_and_saved_preds_cover_it():
    pairs = [json.loads(l) for l in (ROOT / "data/pairs.jsonl").read_text().splitlines()]
    assert len(pairs) == 64 and len({p["category"] for p in pairs}) == 8
    for f in ("claude_ab.json", "claude_ba.json"):
        preds = json.loads((ROOT / "evals/preds" / f).read_text())
        assert set(preds) == {p["pair"] for p in pairs}
