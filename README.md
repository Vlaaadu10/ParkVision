# ParkVision

Real-time parking occupancy monitoring with computer vision (YOLO11 nano), built with Python, Streamlit and SQLite.

https://github.com/user-attachments/assets/539c9aa8-6a59-4111-910b-7d8410fc1e7c

## Features
The app has 3 tabs:
| Tab | What it does |
|---|---|
| **Single image** | Detect the cars and the free or occupied spots on an image |
| **Day analysis** | Analyze every image of a day and show statistics such as occupancy, rush hour, parking durations, spot heatmap and CSV export |
| **Evaluation** | Make a comparison between the app decisions and reality: accuracy, precision, recall, F1, confusion matrix and nevertheless best threshold |

## Installation
In order to run the app you need to do follow this installation steps:
-   Requires Python 3.10 or newer
``` bash
git clone https://github.com/Vlaaadu10/ParkVision.git
cd ParkVision
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
-   *Note*: requirements.txt installs the CPU version of PyTorch, which means no GPU is needed. Being a smaller and simple model is easier to download and test the prototype, having the plus of running on almost any computer and not to be a consuming one, downloading automatically YOLO on the first run.

## Data
For this project, we used the [PKLot](https://huggingface.co/datasets/Voxel51/PKLot) dataset published on Hugging Face, that consists of 12,000+ images every ~5 minutes from three different parking lots from two universities (shortened `PUCPR`, `UFPR04` and `UFPR05`), in various weather conditions. We only used the `PUCPR` images for testing.

A particular asset of the dataset is its rich annotations: every image comes with the polygon boundary and the real occupancy status of each parking spot. This means the spots do not have to be drawn by hand, and the app's decisions can be checked against the real labels, which is what our evaluation is based on. For a different camera or dataset without annotations, the spots would have to be defined manually.

### Data setup
To download the dataset and start processing, you must install `fiftyone` and `huggingface_hub>=0.20.0`, included in `scripts/requirements.txt`, running the command below:

``` bash
pip install -r scripts/requirements.txt
```

FiftyOne provides an already formed dataset, so the purpose of our processing script is to transform it once into simple files, i.e. `.jpg` and `.json` files. These files will be later used by the app in order to read the images to analyze without FiftyOne and loading the 4GB dataset every time.

**Keep in mind that the first run will take longer, because it downloads about 4GB.**

To run the preparing script, the command should be used with the following syntax:

``` bash
python scripts/prepare_parking_lot.py --list                           # prints available days
python scripts/prepare_parking_lot.py --lot ... --days ...             # with the used days
```

We used these commands:

``` bash
python scripts/prepare_parking_lot.py --list
python scripts/prepare_parking_lot.py --lot PUCPR --days 2012-10-11 2012-10-12 2012-10-13
```

and in the `data/` folder, the structure should look like the following:

``` 
data/pklot/PUCPR/
             |____ 2012-10-11
             |____ 2012-10-12
             |____ 2012-10-13
```

each `2012-10-*` subfolder containing pairs of `.jpg` and `.json` files containing an image and its information serialized. Example:

```json
{
  "lot": "PUCPR",
  "day": "2012-10-11",
  "timestamp": "2012-10-11 07:36:48",
  "weather": "rainy",
  "spots": [
    {"id": 1, "points": [[278, 230], [290, 186], [324, 185], [308, 230]], "label": "occupied"},
    {"id": 2, "points": [[325, 185], [355, 185], [344, 233], [310, 233]], "label": "free"},
    ...
  ]
}
```
`points` = spot's corners in pixels, `label` = the real state from the dataset (`occupied`, `free` or `null` for *unknown*). Real files contain ~100 spots, so the JSON list is much longer; here it is truncated.

**Note:** The repository does not contain all photos (~500), but only a sample of the data (in the `sample_data/` folder). It includes 19 images from *PUCPR, 2012-10-11*.

To try the app without downloading the whole dataset and to use the sample data, just set `"dataset_path": "sample_data/pklot"` in `config.json`.

## Running
-   By running this command in the main folder of the project `ParkVision/`
``` bash
streamlit run app.py
```
The settings can be found in `config.json`:
| Setting | Value | Meaning |
|---|---|---|
| `dataset_path` | `data/pklot` | The folder that contains the images and their `.json` files |
| `model` | `yolo11n.pt` | YOLO model used for detection |
| `image_size` | `1920` | We changed to a larger input that makes small cars visible, but comes with a negligible slower time |
| `min_confidence` | `0.05` | The minimum confidence value that is being considered |
| `coverage_threshold` | `0.4` | A spot is occupied if the car covers at least 40% of it |
| `min_frames` | `3` | Consecutive images needed before a spot changes state |
| `db_path` | `parkvision.db` | SQLite database with the saved analyses |

-   *Note*: The detection values were chosen with the experiment described in [Results](#results).

## Usage

### Single image
The app, in the `single-image` tab, analyze one image of the parking lot.

The user has to do 3 simple steps as it follows:

**1. Choose the parking lot and the day**

**2. Choose the image and the time of day of each photo**

Use the `slider` in order to choose time image based on the time    
Optionally change the coverage threshold

**3. Click analyze**

The app then shows:
-   the photo with every spot colored specific with its state(*green* for free and *red* for occupied), and a yellow box around every vehicle
-   the number of free and occupied spots
-   the percentage of `agrees with the dataset` in which the user can see how many images were correctly matched
-   a notification that the analysis was saved in the database

### Day analysis
The app, in the `day-analysis` tab, shows how the parking was used throughout the day, analysing all available pictures for the day.

The tab opens with two select boxes that ask the user to choose the **parking lot** and the **day** on which the analysis should be performed.

Afterwards, a two-way path is offered in the app:

**1. Begin a new analysis**

Click the *Start analysis* button, wait for the progress bar to advance while the images are analysed, and then the stats appear.

**2. Open an existing analysis**

Select the analysis you want to reload and then click the *Open analysis* button and all the stats will be displayed. This funuctionality allows checking previous analyses without re-running the YOLO model on the images. The button will disappear if, for the selected day and/or parking lot, there are no previous analyses.

![Tab1](docs/images/day_analysis_tab1.jpg)

The stats that will be printed are:
#### General metrics
- **Rush hour**: when was the parking lot the busiest throughout the day (the hour with the highest share of occupied spots).
- **Average parking time**: how much time had a car spent, on average, in the parking lot during that day (the average duration of a parking stay).
- **Daily entries/visits**: the number of parking stays (a car occupying a spot) during the day.
- **Unused spots**: how many spots were not used in that day.

#### Occupancy by hour
Shows a bar chart that determines the trend on how the parking lot was occupied during each hour, highlighting and confirming the results of the rush hour metric.

#### Parking spot usage
Shows the exact distribution of how the spots were occupied during the day. The heatmap - composed of a background (the image at the middle timestamp in the interval) with polygons separating the spots drawn on top, shows which were the preferred spots. *Greener* shades mean the spot was rarely used during the day, *yellow* means neutral, *orange* means busy and shades of *red* are used for the spots that are occupied almost all day.

Next to the heatmap, there is a graph showing the top-10 most-used spots during the day, i.e. the spots with the greatest occupancy.

![Tab2](docs/images/day_analysis_tab2.jpg)

#### Longest stay
Another set of metrics showing the **duration of the longest stay** (in hours and minutes), the **spot number** in the set and the **from and to** timestamps between which the spot was occupied.

#### Export to CSV
A button that allows the user to download a `.csv` file with all the occupancy periods, spot id, from, to and minutes (duration) columns.

### Evaluation

## How it works

```mermaid
flowchart LR
    A[Day images] --> B[Detection + spot state]
    B --> C[Group by spot]
    C --> D[Smoothing<br/>min_frames = 3]
    D --> E[Occupancy periods]
    E --> F[(SQLite)]
    B --> F
    F --> G[Statistics + charts]
```

### Detection and spot state

### Day timeline and statistics

The day analysis turns the decisions for every photo of a day into a timeline for each parking spot, and then into statistics.

**1. Analysing every image of the day** (`timeline.analyze_day`)

The images of the chosen day are loaded in time order and each one goes through detection and spot-state decision (see the section above). The result is one decision for every spot in every image. After each image the function reports its progress, which is what the tab uses and shows in the progress bar; 

**2. Grouping by spot** (`group_by_spot`)

The decisions are split by parking spot and sorted by time, so that each spot gets its own timeline of states.

**3. Smoothing the states** (`smooth_states`)

Detection can be wrong on a single image (a shadow, a partially hidden car), which would make a spot flicker between free and occupied. To avoid this, a spot changes its state only after the new state appears in `min_frames` consecutive images (3 by default, set in `config.json`):

| Image | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Detected | free | free | **occupied** | free | occupied | occupied | *occupied* | occupied |
| After smoothing | free | free | **free** | free | free | free | *occupied* | occupied |

The single wrong detection (image 3) is ignored, while three consecutive ones change the state. The trade-off is that start and end times are shifted by about 10 minutes (two images), while durations stay correct; see the [limitations](evaluation/results.md#limitations).

**4. Occupancy periods** (`occupancy_periods`, `daily_timeline`)

From the smoothed timeline, every change from *free* to *occupied* and back gives an occupancy period (spot, start, end, minutes). If a spot is still occupied at the end of the day, its period is closed at the last image. Each period counts as one parking stay.

**5. Saving the analysis** (`run_day_analysis`, `db.py`)

Each run creates a new analysis and saves everything in SQLite, linked by `analysis_id`:

| Table | Contents |
|---|---|
| `analyses` | one row per analysis: parking lot, day, model, time of the run |
| `spot_detection_results` | the decision for every spot in every image, with the real label and the coverage |
| `occupancy_periods` | the occupancy periods computed above |

Because the statistics are read from the database, a saved analysis can be reopened without running YOLO again. The same saved results are used by the Evaluation tab.

**6. Statistics** (`stats.py`)

Every statistic displayed is a SQL query on the chosen analysis:

- **occupancy by hour**: the share of occupied spots in each hour, grouped by hour
- **rush hour**: the hour with the highest occupancy
- **average parking time** and **longest stay**: computed from the occupancy periods
- **most used spots**: total occupied minutes per spot
- **unused spots**: spots that appear in the results but have no occupancy period
- **parking spot heatmap**: each spot is colored by the share of the day it was occupied

## Results

## Tests

## Project structure

## Team

## License
