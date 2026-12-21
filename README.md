# ParkVision

Real-time parking occupancy monitoring with computer vision (YOLO11 nano), built with Python, Streamlit and SQLite.

## Features

## Installation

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

and in the `data/` folder, the structure should look like the following*:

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

*) - The repository does not contain all photos (~500), but only a sample of the data (in the `sample_data/` folder)

## Running

## Usage

### Single image

### Day analysis

### Evaluation

## How it works

### Detection and spot state

### Day timeline and statistics

## Results

## Tests

## Project structure

## Team

## License