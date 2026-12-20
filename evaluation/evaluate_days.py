## Experiment: evaluate the final settings on whole days, against the dataset labels
## Run from the project root: python -m evaluation.evaluate_days
from parkvision.detector import load_model
from parkvision.evaluation import compute_metrics, confusion_counts
from parkvision.models import OCCUPIED, load_config
from parkvision.timeline import analyze_day

DAYS = [("PUCPR", "2012-10-11"),
        ("PUCPR", "2012-10-13")]

config = load_config()
model = load_model(config)
print(f"settings: {config['model']}, imgsz={config['image_size']}, "
      f"conf={config['min_confidence']}, threshold={config['coverage_threshold']}")

## run detection on every image of the day and repet the evaluation
for lot, day in DAYS:
    results = analyze_day(model, config, lot, day)
    labeled = [r for r in results if r["true_label"]]
    real = sum(r["true_label"] == OCCUPIED for r in labeled) / len(labeled)
    detected = sum(r["state"] == OCCUPIED for r in labeled) / len(labeled)
    m = compute_metrics(confusion_counts(results))
    print(f"{lot} {day}: real occupancy {real:.1%}, detected {detected:.1%} | "
          f"accuracy {m['accuracy']:.1%}, precision {m['precision']:.1%}, "
          f"recall {m['recall']:.1%}, F1 {m['f1']:.1%}")