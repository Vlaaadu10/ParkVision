from parkvision.timeline import analyze_day, group_by_spot, smooth_states, occupancy_periods, daily_timeline, run_day_analysis
from datetime import datetime, timedelta

### TESTS FOR SMOOTH_STATES

# A single wrong detection must not change the state
# A minimum of 3 of the same detections must change it
def test_smooth_states_ignores_single_error():
    states = ["free", "free", "occupied", "free", "occupied",
              "occupied", "occupied", "occupied"]

    result = smooth_states(states, min_frames=3)

    assert result == ["free", "free", "free", "free", "free", "free",
                      "occupied", "occupied"]

# On an empty list of states, an empty list of results should be returned
def test_smooth_states_empty_list():
    states = []

    result = smooth_states(states)

    assert result == []

# Alternating states mean detection error, so it should stay as thefirst
# result
def test_smooth_states_aternating_states_free():
    states = ["free", "occupied", "free", "occupied", "free",
              "occupied", "free", "occupied"]
    
    result = smooth_states(states, min_frames=3)

    assert result == ["free"] * 8

def test_smooth_states_aternating_states_occupied():
    states = ["occupied", "free", "occupied", "free", "occupied", "free",
              "occupied", "free"]
    
    result = smooth_states(states, min_frames=3)

    assert result == ["occupied"] * 8

### TESTS FOR OCCUPANCY_PERIODS
# Create a list of times and images every 5 mins since 2012-10-11T08:00:00
START = datetime(2012, 10, 11, 8, 0)

def make_times(count):
    return [START + timedelta(minutes=5 * i ) for i in range(count)]

# Checks if for a random-valued spot with the occupancy interval in the middle
# of the day, the duration is correctly stored
def test_occupancy_periods_middle_of_day():
    states = ["free", "occupied", "occupied", "occupied", "occupied",
              "free", "free", "free", "free"]
    times = make_times(len(states))

    periods = occupancy_periods(7, times, states)

    assert len(periods) == 1
    assert periods[0]["spot_id"] == 7
    assert periods[0]["minutes"] == 20
    assert periods[0]["start"] == datetime(20, 10, 11, 8, 15)
    assert periods[0]["end"] == datetime(20, 10, 11, 8, 35)

# Checks if for a random-valued spot occupied all day, the duration
# is correctly stored
## all day, in this context means that all states stay the same - free or occupied
def test_occupancy_periods_occupied_all_day():
    states = ["occupied"] * 9
    times = make_times(len(states))

    periods = occupancy_periods(7, times, states)

    assert len(periods) == 1
    assert periods[0]["spot_id"] == 7
    assert periods[0]["minutes"] == 40
    assert periods[0]["start"] == datetime(20, 10, 11, 8, 00)
    assert periods[0]["end"] == datetime(20, 10, 11, 8, 40)

def test_occupancy_periods_free_all_day():
    states = ["free"] * 12
    times = make_times(len(states))

    periods = occupancy_periods(7, times, states)

    assert periods == []

### TESTS FOR GROUP_BY_SPOT

### TESTS FOR DAILY_TIMELINE
