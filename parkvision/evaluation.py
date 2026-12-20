## Compare the app's decision with the dataset labels
from parkvision.models import OCCUPIED, FREE

## Count the 4 possible situations between decision made and reality for
## the results that are labeled in the dataset
def confusion_counts(results):
    counts = {"tp": 0, "fp":0, "tn":0, "fn":0}
    for r in results:
        if r["true_label"] is None:
            continue
        predicted_occupied = r["state"] == OCCUPIED
        actually_occupied = r["true_label"] == OCCUPIED
        if predicted_occupied and actually_occupied:
            counts["tp"] += 1
        elif predicted_occupied:
            counts["fp"] += 1
        elif actually_occupied:
            counts["fn"] += 1
        else:
            counts["tn"] += 1
    return counts

## Extract from the 4 possible situations counter accuracy, precision, recall and F1
def compute_metrics(counts):
    tp, fp, tn, fn = counts["tp"], counts["fp"], counts["tn"], counts["fn"]
    total = tp + fp + tn + fn
    accuracy = (tp + tn) / total if total else 0.0
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": accuracy, "precision": precision, "recall": recall, "f1": f1}

## Recalculate the state of each spot for a new threshold, using the coverage already completed
def apply_threshold(results, threshold):
    new_results = []
    for r in results:
        new_r = dict(r)
        new_r["state"] = OCCUPIED if r["coverage"] >= threshold else FREE
        new_results.append(new_r)
    return new_results

## Metrics for several thresholds
def threshold_sweep(results, thresholds):
    rows = []
    for t in thresholds:
        counts = confusion_counts(apply_threshold(results, t))
        rows.append({"threshold": t, **compute_metrics(counts), **counts})
    return rows