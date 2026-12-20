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

    assert result == ["free", "free", "free", "free", "free", "free",
                      "free", "free"]

def test_smooth_states_aternating_states_occupied():
    states = ["occupied", "free", "occupied", "free", "occupied", "free",
              "occupied", "free"]
    
    result = smooth_states(states, min_frames=3)

    assert result == ["occupied", "occupied", "occupied", "occupied",
                      "occupied", "occupied", "occupied", "occupied"]