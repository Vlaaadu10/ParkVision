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

| Default settings (imgsz 640, conf 0.25) | Final settings (imgsz 1920, conf 0.05) |
|---|---|
| ![Before](../docs/images/heatmap_before.jpg) | ![After](../docs/images/heatmap_after.jpg) |

Thus, final settings in `config.json` are: yolo11n, image_size 1920, min_confidence 0.05,
coverage_threshold 0.4.

## Whole days with the final settings (`evaluate_days.py`)

| Day | Real occupancy | Detected occupancy | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| PUCPR 2012-10-11 (weekday) | 67.2% | 66.7% | 98.4% | 99.2% | 98.4% | 98.8% |
| PUCPR 2012-10-13 (Saturday) | 2.8% | 3.5% | 99.3% | 80.4% | 100.0 % | 89.1% |

The detected occupancy is very close to the real one (0.5% difference for a busier day and 0.7% difference for a weekend day), in correlation with the accuracy, precision and recall scores.

### Saturday

**Accuracy is high (98% +)**, because on a Saturday almost all day the parking spots are empty, so they are consequently correctly recognised by the app. Since there are about 155 images and 100 spots per image, it means the total number of decisions is around 15,500, so 0.7% of them means ~100 of those 15,500 are wrong. On its own, accuracy can be misleading here, but in the larger picture, ~100 wrong decisions barely change it, because almost all spots are free.

**Precision highlights the previous mentioned "false alarms"**, since the real cars are much fewer compared to the spots.

**The perfect recall** shows that the model tends to make mistakes in only one direction - it sees a car that is not there, rather than missing an existent one. It is an effect of the small confidence threshold (0.05), created especially to not lose track of smaller cars, so its price means a few false detections.

### Thursday

For the weekday, there are around 185 images x 100 spots = ~18,500 decisions to make. Here, the **accuracy is relevant and great**, because there is a mix of occupied and free parking spots, but in similar proportions. The **number of false alarms on Thursday and Saturday is about the same**, but the lower precision in weekends is determined by a fewer number of real cars in the parking lot.

The **precision is close to perfection**, while the **recall shows different mistakes than the weekend one** - here, there are some more cars undetected than false alarms. One reason for this may be the fact that cars are closer one to another when the parking is full, so they may be partially covered or seen only halfway.

## Limitations
**1. False alarms when the parking is nearly empty**

Around 100 false detections per day, no matter a weekday or a weekend day --> determined by the small confidence threshold, that, while it may not miss small cars, it keeps shadows or other objects.

Effect: it makes precision fall to ~80% on a free parking lot; could use a higher threshold for days with little occupancy.

**2. Missed cars in an (almost) full parking lot**

Thursday results show ~1.6% of the cars were missed during the day --> determined by cars partially covering other cars or sticking to each other.

Effect: slightly underestimated occupancy at rush hour.

**3. Model is not trained specifically on parking lots**

YOLO11 Nano is trained on general COCO-type images* (Common Objects in Context) --> we needed a bigger image size to find small cars and retraining the model on PKLot would be the natural next step.

*) - This was one of the main challenges, but also motivation for us in creating this app.

**4. Analysis speed**

A bigger image size (1920) means the analysis runs a couple of times slower on the CPU (we measured ~1 min per day-analysis), which is not desirable for a real-time camera, but acceptable for interpreting and analysing.

**5. Smoothing images shifts timestamps**

In order to minimise the number of false detections, we chose a threshold of minimum 3 frames to show the same status of a parking spot before categorising it as `free` or `occupied`. That shifts the `start_time` and `end_time` with ~10 mins on average (i.e. the timestamp of the third consecutive and consistent frame). Overall, the duration is still correct, but with a ~5 min precision (the interval between frames, so we cannot say exactly when the car arrived, since the camera is not real time and we are not analysing videos).

**6. Test coverage**

The results were checked on one camera (PUCPR), two days and daylight only (the dataset has no night images), so the performance on other parking lots or at night is unknown. Also, we do not want to create overhead in the repository (we offer the opportunity and guidance in [README.md](../README.md#data-setup) on how to download the dataset and use the app on a different set of pictures). The spots are the one annotated in the dataset, so for a new camera they need to be manually redefined.