## The experiment is which YOLO settings detect the cars best on pklot?
## It tries every combination of model, imgsize and confidence of one day and prints the accuracy
## Run from the project root(ParkVision): python -m evaluation.tune_detection
from ultralytics import YOLO
from parkvision.dataset import load_day
from parkvision.detector import detect
from parkvision.evaluation import threshold_sweep
from parkvision.spots import analyze_image
from parkvision.models import load_config

LOT, DAY = "PUCPR", "2012-10-11"
MODELS = ["yolo11n.pt", "yolo11s.pt"]
IMAGE_SIZES = [640, 1280, 1920]
CONFIDENCES = [0.05, 0.1, 0.25]
THRESHOLDS = [0.2, 0.3, 0.4]

config = load_config()
frames = load_day(LOT, DAY, config["dataset_path"])[::30]

## try every combination of model, image size and confidence
for model_name in MODELS:
    model = YOLO(model_name)
    for image_size in IMAGE_SIZES:
        for conf in CONFIDENCES:
            results = []
            for frame in frames:
                detections = detect(model, frame["image_path"], conf, image_size)
                results.extend(analyze_image(frame, detections, threshold=0.4))
            for row in threshold_sweep(results, THRESHOLDS):
                print(f"{model_name} imgsz={image_size} conf={conf} "
                      f"threshold={row['threshold']}: accuracy {row['accuracy']:.1%}, "
                      f"recall {row['recall']:.1%}")