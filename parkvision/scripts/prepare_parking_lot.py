import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

from PIL import Image
from fiftyone.utils.huggingface import load_from_hub

OUTPUT_DIR = Path("data/pklot")

LABELS = {
    "occupied": "occupied",
    "not occupied": "free",
}

# Returns parking spot corners as coordinates
def polygon_points(polyline):
    points_list = []

    if polyline.points is None:
        points = []
    else:
        points = polyline.points

    if points and isinstance(points[0][0], (list, tuple)):
        points = points[0]
        for x, y in points:
            points_list.append(float(x), float(y))

    return points_list



