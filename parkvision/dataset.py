import json
from datetime import datetime
from pathlib import Path

DATA_DIR = "data/pklot"
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

def load_record(image_path):
	image_path = Path(image_path)
	info = json.loads(image_path.with_suffix(".json").read_text())

	spots = []
	for spot in info["spots"]:
		spots.append({
			"id": spot["id"],
			"points": [tuple(point) for point in spot["points"]],
			"label": spot["label"],
		})

	return {
		"image_path": str(image_path),
		"timestamp": datetime.strptime(info["timestamp"], TIMESTAMP_FORMAT),
		"lot": info["lot"],
		"weather": info["weather"],
		"day": info["day"],
		"spots": spots,
	}
