import json
from datetime import datetime

from parkvision.dataset import (load_frame, list_existing_parking_lots,
                                list_available_days_for_lot, list_daily_images, load_day)


# Creates one model photo (an empty .jpg) and its .json file, like prepare_parking_lot.py does
def make_frame(data_dir, lot, day, time, label="occupied"):
    folder = data_dir / lot / day
    folder.mkdir(parents=True, exist_ok=True)

    name = f"{day}_{time.replace(':', '_')}"
    (folder / f"{name}.jpg").write_bytes(b"")
    (folder / f"{name}.json").write_text(json.dumps({
        "lot": lot,
        "day": day,
        "timestamp": f"{day} {time}",
        "weather": "sunny",
        "spots": [{"id": 1, "points": [[10, 20], [50, 20], [50, 60], [10, 60]], "label": label}],
    }))
    return folder / f"{name}.jpg"

# Lots and days are read from the folder names, in sorted order
def test_lists_lots_and_days(tmp_path):
    make_frame(tmp_path, "UFPR04", "2012-12-08", "10:00:00")
    make_frame(tmp_path, "PUCPR", "2012-10-13", "10:00:00")
    make_frame(tmp_path, "PUCPR", "2012-10-11", "10:00:00")

    assert list_existing_parking_lots(tmp_path) == ["PUCPR", "UFPR04"]
    assert list_available_days_for_lot("PUCPR", tmp_path) == ["2012-10-11", "2012-10-13"]


# Images come sorted by time and images without a .json file are skipped
def test_daily_images_sorted_and_without_json_skipped(tmp_path):
    make_frame(tmp_path, "PUCPR", "2012-10-11", "15:00:00")
    make_frame(tmp_path, "PUCPR", "2012-10-11", "08:00:00")
    (tmp_path / "PUCPR" / "2012-10-11" / "no_json.jpg").write_bytes(b"")

    images = list_daily_images("PUCPR", "2012-10-11", tmp_path)

    assert len(images) == 2
    assert images[0].endswith("2012-10-11_08_00_00.jpg")
    assert images[1].endswith("2012-10-11_15_00_00.jpg")


# load_frame turns the time into a datetime and the corners into tuples
def test_load_frame_converts_types(tmp_path):
    image_path = make_frame(tmp_path, "PUCPR", "2012-10-11", "08:05:00", label="free")

    frame = load_frame(image_path)

    assert frame["lot"] == "PUCPR"
    assert frame["timestamp"] == datetime(2012, 10, 11, 8, 5, 0)
    assert frame["spots"][0]["points"][0] == (10, 20)
    assert frame["spots"][0]["label"] == "free"


# load_day returns one frame for every image of the day
def test_load_day_returns_all_frames(tmp_path):
    for time in ["08:00:00", "08:05:00", "08:10:00"]:
        make_frame(tmp_path, "PUCPR", "2012-10-11", time)

    frames = load_day("PUCPR", "2012-10-11", tmp_path)

    assert len(frames) == 3
    assert frames[0]["timestamp"] < frames[1]["timestamp"] < frames[2]["timestamp"]