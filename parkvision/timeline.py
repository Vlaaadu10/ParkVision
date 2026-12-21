from parkvision import detector, spots
from parkvision.dataset import load_day
from parkvision.db import create_analysis, save_spot_results, save_periods

DEFAULT_MIN_FRAMES = 3

# Creates a list of detection results in timestamp order
def analyze_day(model, config, lot, day, on_progress=None):
    daily_frames = load_day(lot, day, config["dataset_path"])
    daily_results = []

    for i, frame in enumerate(daily_frames):
        detections = detector.detect(model, frame["image_path"], config["min_confidence"], config["image_size"])
        frame_results = spots.analyze_image(frame, detections, config["coverage_threshold"])

        daily_results.extend(frame_results)

        if on_progress is not None:
            on_progress(i + 1, len(daily_frames))

    return daily_results

# Groups the initial daily list of results by parking spots, keeping timestamp order
def group_by_spot(daily_results):
    spots_map = {}

    for result in daily_results:
        spot_id = result["spot_id"]
        if spot_id not in spots_map:
            spots_map[spot_id] = []

        spots_map[spot_id].append(result)

    for spot_id in spots_map:
        spots_map[spot_id].sort(key=lambda r: r["timestamp"])

    return spots_map

# Changes a parking spot's status (free/occupied) if a minimum of min_frames show the
# same status consecutively
def smooth_states(states, min_frames=DEFAULT_MIN_FRAMES):
    if not states:
        return []

    current = states[0]
    different_frames = 0
    smoothed_states = []

    for state in states:
        if state == current:
            different_frames = 0
        else:
            different_frames += 1
            if different_frames >= min_frames:
                current = state
                different_frames = 0
        smoothed_states.append(current)

    return smoothed_states

# Computes the occupancy period of a parking spot and creates a map with all revelant
# fields for a spot
def occupancy_periods(spot_id, timestamps, states, min_frames=DEFAULT_MIN_FRAMES):
    smoothed_states = smooth_states(states, min_frames)

    start_time = None
    periods = []
    for timestamp, state in zip(timestamps, smoothed_states):
        if state == "occupied" and start_time is None:
            start_time = timestamp
        if state == "free" and start_time is not None:
            periods.append({
                "spot_id": spot_id,
                "start": start_time,
                "end": timestamp,
                "minutes": (timestamp - start_time).total_seconds() / 60,
                })
            start_time = None

    if start_time is not None:
        periods.append({
                "spot_id": spot_id,
                "start": start_time,
                "end": timestamps[-1],
                "minutes": (timestamps[-1] - start_time).total_seconds() / 60,
        })

    return periods

# Computes daily occupancy activity = all ocupancy periods of a day, for every parking spot
def daily_timeline(daily_results, min_frames=DEFAULT_MIN_FRAMES):
    sorted_by_spot = group_by_spot(daily_results)
    all_periods = []

    for spot_id, spot_detection_results in sorted_by_spot.items():
        states = [res["state"] for res in spot_detection_results]
        timestamps = [res["timestamp"] for res in spot_detection_results]
        
        all_periods.extend(occupancy_periods(spot_id, timestamps, states, min_frames))

    return all_periods

# Runs an analysis with the given configurations, on the given parking lot and on the given
# day, saving/returning both the results, analysis id and periods for the GUI
def run_day_analysis(model, config, lot, day, on_progress=None):
    results = analyze_day(model, config, lot, day, on_progress)
    periods = daily_timeline(results, config["min_frames"])

    analysis_id = create_analysis(config["db_path"], lot, day, config["model"])

    save_spot_results(config["db_path"], analysis_id, results)
    save_periods(config["db_path"], analysis_id, periods)

    return (analysis_id, results, periods)
