from ultralytics import YOLO

VEHICLES = {"car", "truck", "bus", "motorcycle"}

def load_model(config):
    return YOLO(config["model"])

def detect(model, image, min_confidence = 0.25):
    result = model(image, verbose=False)[0]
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
