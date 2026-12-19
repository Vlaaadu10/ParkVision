## Parking lots state from an image
from shapely.geometry import Polygon, box as make_box
from parkvision.models import OCCUPIED, FREE
from PIL import Image, ImageDraw

## colors for each state: format RGB(red, green, blue)
COLORS = {OCCUPIED: (220, 50, 50), FREE: (40, 180, 90)}

## How much does the car cover the spot
def coverage(spot, detection):
    spot_shape = Polygon(spot["points"])
    ## unpacking
    car_shape = make_box(*detection["box"])
    if spot_shape.area == 0:
        return 0.0
    return spot_shape.intersection(car_shape).area / spot_shape.area

## The maximum cover of a spot
def best_coverage(spot, detections):
    return max((coverage(spot, d) for d in detections), default=0.0)

## For each parking spot returns the occupancy stats
def analyze_image(image, detections, threshold):
    result = []
    for spot in image["spots"]:
        cov = best_coverage(spot, detections)
        if cov >= threshold:
            state = OCCUPIED
        else:
            state = FREE
        result.append({
            "spot_id": spot["id"],
            "camera": image["lot"],
            "timestamp": image["timestamp"],
            "coverage": cov,
            "state": state,
            "true_label": spot["label"],
        })
    return result

## Draw the spots and the detected cars in the image
def draw_spots(image_path, spots, result, detections=()):
    ## the forth channel(A stands for alpha) marks the transparency
    picture = Image.open(image_path).convert("RGBA")
    ## transparent layer: we draw on it, then blend it over the photo
    overlay = Image.new("RGBA", picture.size, (0,0,0,0))
    draw = ImageDraw.Draw(overlay)

    states = {r["spot_id"]: r["state"] for r in result}
    for spot in spots:
        color = COLORS.get(states.get(spot["id"]), (150, 150, 150))
        draw.polygon(spot["points"], fill = color + (90, ), outline = color + (255, ))
    for d in detections:
        draw.rectangle(d["box"], outline = (255, 210, 0, 255), width = 2)
    return Image.alpha_composite(picture, overlay).convert("RGB")

### Functions to create a better visual experience during an analysis
### Each parking spot will be colored green->red based on how occupied it was
### during that day

# Determines the color used to draw on the parking spot
def create_color(share):
    share = max(0.0, min(1.0, share))
    if share < 0.5:
        return (round(255 * share * 2), 255, 0)
    return (255, round(255 * (1 - share) * 2), 0)

# Colors a polygon over the parking spot in the corresponding color, green = rather
# unoccupied that day, red = rather occupied that day
def draw_spot_heatmap(image_path, spots, minutes_per_spot, day_minutes):
    picture = Image.open(image_path).convert("RGBA")
    overlay = Image.new("RGBA", picture.size, (0,0,0,0))
    draw = ImageDraw.Draw(overlay)

    for spot in spots:
        minutes = minutes_per_spot.get(spot["id"], 0)
        if day_minutes > 0:
            share = minutes / day_minutes
        else:
            share = 0
        color = create_color(share)
        draw.polygon(spot["points"], fill = color + (90,), outline=color + (255,))

    return Image.alpha_composite(picture, overlay).convert("RGB")