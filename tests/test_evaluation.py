## Tests for the evaluation metrics
from parkvision.evaluation import confusion_counts, apply_threshold, compute_metrics

## Create a fake spot result only with the fields the metrics use
def r(coverage, state, true_label):
    return {"coverage": coverage, "state": state, "true_label": true_label}

## One result for each case, otherwise ignored if there's not a label
RESULTS = [
    r(0.9, "occupied", "occupied"), ## TP
    r(0.5, "occupied", "free"),     ## FP
    r(0.1, "free", "occupied"),     ## FN
    r(0.0, "free", "free"),         ## TN
    r(0.0, "free", None),           ## no label
]

## Each case is counted once
def test_confusion_counts():
    assert confusion_counts(RESULTS) == {"tp": 1, "fp": 1, "tn": 1, "fn": 1}

## One of each case gives 50% for every metric 
def test_metrics():
    m = compute_metrics({"tp": 1, "fp": 1, "tn": 1, "fn": 1})
    assert m["accuracy"] == 0.5 and m["precision"] == 0.5 and m["recall"] == 0.5

## Treat the case if there are no results at all instead of divison by zero
def test_metrics_empty():
    m = compute_metrics({"tp": 0, "fp": 0, "tn": 0, "fn": 0})
    assert m == {"accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1": 0.0}

## A new threshold changes the copy, not the original results
def test_apply_threshold_copies():
    new = apply_threshold(RESULTS, 0.6)
    assert new[1]["state"] == "free"
    assert RESULTS[1]["state"] == "occupied"