import streamlit as st
from pathlib import Path
from parkvision import dataset, timeline, stats

# Trurn the rush hour dictionary extracted from the db into a short text
# possible to display as a metric in the GUI
def format_rush_hour(rush_hour):
    if rush_hour is None:
        return "-"
    return f"{rush_hour['hour']}:00 ({rush_hour['occupancy']:.0%})"

# Draws the day-analysis tab - selects parking lot and day, button to start
# analysis, prints metrics and infographs
def render(config, model):
    st.header("Day analysis")
    data_dir = config["dataset_path"]

    if not Path(data_dir).is_dir():
        st.warning(f"Dataset folder '{data_dir}' not found. Run scripts/prepare_parking_lot.py first.")
        return

    lot = st.selectbox("Parking lot", dataset.list_existing_parking_lots(data_dir), key="day_lot")
    day = st.selectbox("Day", dataset.list_available_days_for_lot(lot, data_dir), key="day_day")

    if st.button("Start analysis", type="primary"):
        """ TODO PROGRESS BAR INSTEAD OF SPINNER
        bar = st.progress(0, text="Starting...")

        for i in range(100):
            (analysis_id, results, periods) = timeline.run_day_analysis(model, config, lot, day)
            bar.progress(i + 1, text=f"Analysing... {i + 1}%")

        bar.empty()
        st.success("Done!")
        """
        with st.spinner("Analysing the day..."):
            (analysis_id, results, periods) = timeline.run_day_analysis(model, config, lot, day)

        st.session_state["day_analysis"] = {"id": analysis_id,
                                             "lot": lot,
                                             "day": day
                                            }
        st.success(f"Done! Saved as analysis #{analysis_id}")

    current_analysis = st.session_state.get("day_analysis")
    if current_analysis is None:
        st.info("Choose a parking lot and a day, then press Start analysis.")
        return

    analysis_id = current_analysis["id"]
    st.subheader("Analysis stats")
    st.caption(f"Analysis #{analysis_id} | {current_analysis['lot']} | {current_analysis['day']}")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Rush hour", format_rush_hour(stats.rush_hour(config["db_path"], analysis_id)))
    col2.metric("Average parking time", f"{stats.average_parking_time(config["db_path"], analysis_id):.0f} min")
    col3.metric("Daily parking entries", stats.total_visits(config["db_path"], analysis_id))
    col4.metric("Unused spots", stats.unused_spots(config["db_path"], analysis_id))

    st.session_state["analysis_id"] = analysis_id