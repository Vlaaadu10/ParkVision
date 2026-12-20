## Vehicle detection with YOLO
from ultralytics import YOLO

VEHICLES = {"car", "truck", "bus", "motorcycle"}

## Load the YOLO model named in config.json
def load_model(config):
    return YOLO(config["model"])

## Run YOLO on one image and return the vehicles found
def detect(model, image, min_confidence = 0.25, image_size = 640):
    ## the model returns one result per image, added imgsz in order to have bigger input so small cars are visible
    result = model(image, imgsz=image_size, conf=min_confidence, verbose=False)[0]
    detections = []
    for box in result.boxes:
        label = result.names[int(box.cls)]
        confidence = float(box.conf)
        if label not in VEHICLES or confidence < min_confidence:
            continue
        detections.append({
            "box": tuple(box.xyxy[0].tolist()),
            "label": label,
            "confidence": confidence,
        })
    return detections
