import json
from datetime import datetime
from pathlib import Path

DATA_DIR = "data/pklot"
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

# Returns contents of a photo (image path, parking lot, time, day, weather and all parking spots)
def load_frame(image_path):
    image_path = Path(image_path)
    json_content = json.loads(image_path.with_suffix(".json").read_text())

    parking_spots = []
    for spot in json_content["spots"]:
        parking_spots.append({
            "id": spot["id"],
            "points": [tuple(point) for point in spot["points"]],
            "label": spot["label"],
        })

    frame = {
        "image_path": str(image_path),
        "lot": json_content["lot"],
        "timestamp": datetime.strptime(json_content["timestamp"], TIMESTAMP_FORMAT),
        "day": json_content["day"],
        "weather": json_content["weather"],
        "spots": parking_spots,
    }

    return frame

# Creates a list of all existing parking lots
def list_existing_parking_lots(data_dir=DATA_DIR):
    pk_lots = []
    for p in Path(data_dir).iterdir():
        if p.is_dir():
            pk_lots.append(p.name)

    return sorted(pk_lots)


# Creates a list of all monitored days for a parking lot
def list_available_days_for_lot(lot, data_dir=DATA_DIR):
    lot_dir = Path(data_dir) / lot
    days = []
    for p in lot_dir.iterdir():
        if p.is_dir():
            days.append(p.name)

    return sorted(days)

# cReates a list of all images in a day, sorted hourly
def list_daily_images(lot, day, data_dir=DATA_DIR):
    day_dir = Path(data_dir) / lot / day
    images = []
    for image in day_dir.glob("*.jpg"):
        if image.with_suffix(".json").exists():
            images.append(image)

    images.sort()

    images_names = []
    for image in images:
        images_names.append(str(image))

    return images_names

# Creates a list with all images in a day
def load_day(lot, day, data_dir=DATA_DIR):
    daily_list = []
    for path in list_daily_images(lot, day, data_dir):
        daily_list.append(load_frame(path))

    return daily_list
