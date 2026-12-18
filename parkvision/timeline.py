
def analyze_day(model, config, lot, day):
    daily_frames = load_day(lot, day)
    daily_results = []

    for frame in daily_frames:
        detections = detector.detect(model, frame["image_path"], config["min_confidence"])
        frame_results = spots.analyze_image(frame, detections, config["coverage_threshold"])

        daily_results.extend(frame_results)

    return daily_results


def group_by_spot(daily_results):
    spots_set = {}

    for result in daily_results:
        spot_id = result["spot_id"]
        if spot_id not in spots_set:
            spots_set[spot_id].append(result)

    for spot_id in spots_set:
        spots_set[spot_id].sort(key=lambda r: r["timestamp"])

    return spots_set

def smooth_states(states, min_frames):
    current = states[0]
    diferent_frames = 0
    smoothed_states = []

    for state in states:
        if state == current:
            diferent_frames = 0
        else:
            diferent_frames += 1
            if diferent_frames >= min_frames:
                current = state
                diferent_frames = 0
        smoothed_states.append(current)

    return smoothed_states

