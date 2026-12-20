# *Detection experiments*

## Problem
-   Using the default YOLO settings (yolo11n, imgsz=640, conf=0.25), the app didn't find any cars and on PUCPR, 2012-10-11 (67.2% of the spots really occupied) it detected only 0.6% as occupied, with 33.4% accuracy, which was a trembling result.


Doing a `diagnosis` on one midday image with 93 occupied spots:
-   The spot coordinates were correct
-   At imgsz = 640, conf = 0.25 YOLO found just one car in comparison with imgsz = 1280 and conf = 0.1 where it found 42. The conclusion was that the cars are small in PUCPR images, so the default input size was too low.

## Settings tried (`tune_detection.py`)

| Model | imgsz | conf | Accuracy (threshold 0.4) |
|---|---|---|---|
| yolo11n | 1280 | 0.10 | 75.0% |
| yolo11n | 1280 | 0.05 | 82.4% |
| yolo11s | 1280 | 0.05 | 88.0% |
| yolo11n | 1920 | 0.10 | 97.4% |
| yolo11s | 1920 | 0.05 | 98.7% |
| **yolo11n** | **1920** | **0.05** | **98.9%** |

- the image size matters most, a lower confidence helps, the coverage threshold matters little
- the small model brings nothing over nano at 1920, so we kept nano

Thus, final settings in `config.json` are: yolo11n, image_size 1920, min_confidence 0.05,
coverage_threshold 0.4.

## Whole days with the final settings (`evaluate_days.py`)

| Day | Real occupancy | Detected | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| PUCPR 2012-10-11 (weekday) | | | | | | |
| PUCPR 2012-10-13 (Saturday) | | | | | | |

## Limitations
-   