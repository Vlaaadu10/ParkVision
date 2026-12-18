## Parking lots state from an image
from shapely.geometry import Polygon, box as make_box
from parkvision.models import OCCUPIED, FREE

## How much does the car cover the spot
def coverage(spot, detection):
    spot_shape = Polygon(spot["polygon"])
    ## unpacking
    car_shape = make_box(*detection["box"])
    if spot_shape.area == 0:
        return 0.0
    return spot_shape.intersection(car_shape).area / spot_shape.area

## The maximum cover of a spot
def best_coverage(spot, detections):
    return max((coverage(spot, d) for d in detections), default=0.0)

## For each parking spot returns the occupancy stats
def analyze_image(image, detections, threshold):
    result = []
    for spot in image["spots"]:
        cov = best_coverage(spot, detections)
        if cov >= threshold:
            state = OCCUPIED
        else:
            state = FREE
        result.append({
            "spot_id": spot["spot_id"],
            "camera": image["camera"],
            "timestamp": image["timestamp"],
            "coverage": cov,
            "state": state,
            "true_label": image["labels"].get(spot["spot_id"]),
        })
    return result