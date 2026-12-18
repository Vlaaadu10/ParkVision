import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

from PIL import Image
from fiftyone.utils.huggingface import load_from_hub

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

OUTPUT_DIR = Path("data/pklot")

LABELS = {
    "occupied": "occupied",
    "not occupied": "free",
}

# Returns parking spot corners as coordinates
def polygon_points(polyline):
    if polyline.points is None:
        points = []
    else:
        points = polyline.points

    if points and isinstance(points[0][0], (list, tuple)):
        points = points[0]
    
    points_list = []
    for x, y in points:
        points_list.append((float(x), float(y)))

    return points_list

# Returns the necessary information from an image - parking lot, date and time
def sample_info(sample):
    timestamp = sample["parking_timestamp"]
    if timestamp is None or sample["source"] is None:
        return None

    return sample["source"].upper(), timestamp.strftime("%Y-%m-%d"), timestamp

# Prints how many images are associated with eevry day in the dataset
def list_available_images(dataset):
    counts = Counter()
    for sample in dataset.iter_samples(progress=True):
        info = sample_info(sample)
        if info:
            counts[(info[0], info[1])] += 1

    for (lot, day), n in sorted(counts.items()):
        print(f"{lot:7} {day} {n:4} images")

# Copies the image from the dataset to the output folder and creates a JSON file
# in a readable format with the image contents
def export_sample(sample, lot, day, timestamp):
    folder = OUTPUT_DIR / lot / day
    folder.mkdir(parents=True, exist_ok=True)

    name = timestamp.strftime("%Y-%m-%d_%H_%M_%S")
    image_path = folder / f"{name}.jpg"
    shutil.copy(sample.filepath, image_path)

    width, height = Image.open(image_path).size

    spots = []
    parking_spaces = sample["parking_spaces"]

    if parking_spaces is not None and parking_spaces.polylines:
        polylines = parking_spaces.polylines
    else:
        polylines = []

    for polyline in polylines:
        points = []
        for x, y in polygon_points(polyline):
            points.append((round(x * width), round(y * height)))

        if len(points) < 3:
            continue

        spot_id = getattr(polyline, "space_id", None)
        if spot_id is None:
            spot_id = getattr(polyline, "index", None)
        # if dataset provides no idx
        if spot_id is None:
            spot_id = len(spots) + 1

        status = getattr(polyline, "occupancy_status", None)
        spots.append({
            "id": int(spot_id),
            "points": points,
            "label": LABELS.get(status),
        })

    if sample["weather"] is None:
        weather = None
    else:
        weather = sample["weather"].label

    frame = {
        "lot": lot,
        "day": day,
        "timestamp": timestamp.strftime(TIMESTAMP_FORMAT),
        "weather": weather,
        "spots": spots,
    }

    image_path.with_suffix(".json").write_text(json.dumps(frame, indent=2))

# Saves all images of the given parking in the given day
def export_days(dataset, lot, days):
    days = set(days)
    exported_count = 0

    for sample in dataset.iter_samples(progress=True):
        info = sample_info(sample)
        if info and info[0] == lot and info[1] in days:
            export_sample(sample, info[0], info[1], info[2])
            exported_count += 1

    print(f"Saved {exported_count} images to {OUTPUT_DIR / lot}")

def main():
    parser = argparse.ArgumentParser(description="Preparing PKLot for ParkVision")
    
    parser.add_argument("--list", action="store_true", help="print available days")
    parser.add_argument("--lot", help="parking: PUCPR, UFPR04, UFPR05")
    parser.add_argument("--days", nargs="+", help="days to save, e.g. 2012-09-11")

    args = parser.parse_args()

    dataset = load_from_hub("Voxel51/PKLot")

    if args.list:
        list_available_images(dataset)
    elif args.lot and args.days:
        export_days(dataset, args.lot.upper(), args.days)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()