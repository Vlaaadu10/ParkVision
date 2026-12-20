## Tests for the spots occupancy logic of one image
from datetime import datetime

from parkvision.spots import coverage, best_coverage, analyze_image
SPOT = {"id": 1, "points": [(0, 0), (100, 0), (100, 100), (0, 100)], "label": "occupied"}

## Create a fake YOLO detection from its box corners
def car(x1, y1, x2, y2):
    return {"box": (x1, y1, x2, y2), "label": "car", "confidence": 0.9}

## A car that covers the whole spot covers 100%, one that is far away covers 0#
def test_coverage_full_and_none():
    assert coverage(SPOT, car(0, 0, 100, 100)) == 1.0
    assert coverage(SPOT, car(200, 200, 300, 300)) == 0.0

## The car covers the left half of the spot
def test_coverage_partial():
    assert coverage(SPOT, car(0, 0, 50, 100)) == 0.5

## The spot's coverage is the largest one among all cars
def test_best_coverage_takes_the_biggest_car():
    cars = [car(0, 0, 20, 100), car(0, 0, 80, 100)]
    assert best_coverage(SPOT, cars) == 0.8
    assert best_coverage(SPOT, []) == 0.0

## Tell if analye_image decides correctly the state of a spot based on the threshold
def test_analyze_image_uses_threshold():
    frame = {"lot": "TEST", "timestamp": datetime(2012, 12, 7, 10), "spots": [SPOT]}
    results = analyze_image(frame, [car(0, 0, 50, 100)], threshold=0.4)
    assert results[0]["state"] == "occupied"
    assert results[0]["true_label"] == "occupied"
    results = analyze_image(frame, [car(0, 0, 30, 100)], threshold=0.4)
    assert results[0]["state"] == "free"