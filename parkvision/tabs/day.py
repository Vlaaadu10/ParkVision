import streamlit as st
from pathlib import Path
from parkvision import dataset, timeline, stats, spots, db
from datetime import datetime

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
        bar = st.progress(0, text="Starting...")

        def show_progress(done, total):
            bar.progress(done / total, text=f"Analysing image {done} of {total} ({done / total:.0%})...")

        (analysis_id, results, periods) = timeline.run_day_analysis(model, config, lot, day, show_progress)
        bar.empty()
       
        st.session_state["day_analysis"] = {"id": analysis_id,
                                             "lot": lot,
                                             "day": day
                                            }
        st.success(f"Done! Saved as analysis #{analysis_id}")

    list_previous_analyses(config["db_path"], lot, day)

    current_analysis = st.session_state.get("day_analysis")
    if current_analysis is None:
        st.info("Choose a parking lot and a day, then press Start analysis.")
        return

    analysis_id = current_analysis["id"]

    st.subheader("Analysis stats")
    display_metrics(config["db_path"], analysis_id, current_analysis)

    display_hourly_chart(config["db_path"], analysis_id)

    st.markdown("#### Parking spot usage")
    st.caption("How the parking spots were preferred throughout the day")
    heatmap_col, graph_col = st.columns(2)
    display_heatmap(config["db_path"], analysis_id, current_analysis["lot"], current_analysis["day"], data_dir, heatmap_col)
    display_most_used_spots(config["db_path"], analysis_id, graph_col)

    display_longest_stay(config["db_path"], analysis_id)

    display_csv_exports(config["db_path"], analysis_id, current_analysis)

# Section that allows a previously made analysis to be displayed, not rerun
def list_previous_analyses(db_path, lot, day):
    st.markdown("#### Open a previous analysis")
    previous_analyses = db.list_day_analyses(db_path, lot, day)

    labels = {a["id"]: f"#{a['id']} - {a['created_at'].replace('T', ' ')[:16]}"
              for a in previous_analyses}
    if previous_analyses:
        prev_analysis_id = st.selectbox("Previous day analysis", list(labels), format_func=lambda i: labels[i], key="day_previous")

        if st.button("Open analysis"):
            st.session_state["day_analysis"] = {"id": prev_analysis_id,
                                                "lot": lot,
                                                "day": day
                                               }

# prints and layouts the main metrics of the analysis
def display_metrics(db_path, analysis_id, current_analysis):
    st.markdown("#### Metrics")
    st.caption(f"Analysis #{analysis_id} | {current_analysis['lot']} | {current_analysis['day']}")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Rush hour", format_rush_hour(stats.rush_hour(db_path, analysis_id)))
    col2.metric("Average parking time", f"{stats.average_parking_time(db_path, analysis_id):.0f} min")
    col3.metric("Daily parking entries", stats.total_visits(db_path, analysis_id))
    col4.metric("Unused spots", stats.unused_spots(db_path, analysis_id))

# Prints the graph showing occupancy by hours
def display_hourly_chart(db_path, analysis_id):
    st.markdown("#### Occupancy by hour")

    st.caption("Share of parking spots occupied in each hour of the day")

    data_from_db = stats.occupancy_by_hour(db_path, analysis_id)
    chart_data = []

    for row in data_from_db:
        chart_data.append({"hour": row["hour"], "occupancy": row["occupancy"] * 100})

    st.bar_chart(data=chart_data,
                 x="hour",
                 y="occupancy",
                 x_label="Hour",
                 y_label="Overall occupancy (%)",
                 color="#FF4B4B"
                 )

# Prints the image with spots covered by polygons colored corresponding to
# how busy/chosen was that spot during the day
def display_heatmap(db_path, analysis_id, lot, day, data_dir, column):
    daily_images = dataset.load_day(lot, day, data_dir)
    middle_image = daily_images[len(daily_images) // 2]

    total_analysis_time_mins = (daily_images[-1]["timestamp"] - daily_images[0]["timestamp"]).total_seconds() / 60 

    minutes_per_spot = stats.occupancy_per_spot(db_path, analysis_id)

    heatmap = spots.draw_spot_heatmap(middle_image["image_path"], middle_image["spots"],
                                      minutes_per_spot, total_analysis_time_mins)

    column.image(heatmap, caption="Green = rarely used, red = occupied almost all day", width="stretch")

# Prints the graph showing the most used spots during the day, in correlation
# with the image above
def display_most_used_spots(db_path, analysis_id, column):
    data_from_db = stats.most_used_spots(db_path, analysis_id, no_of_spots=10)
    chart_data = []
    
    for row in data_from_db:
        chart_data.append({"spot_id": f"#{row['spot_id']}", "total_occupancy": row["total_occupancy"]})

    column.bar_chart(data=chart_data,
                     x="spot_id",
                     y="total_occupancy",
                     x_label="Spot",
                     y_label="Daily occupancy (min)",
                     color="#FF4B4B"
                     )

# Prints the longest stay in the parking lot, as a metric
def display_longest_stay(db_path, analysis_id):
    st.markdown("#### Longest stay")
    
    longest_stay = stats.max_parking_time(db_path, analysis_id)

    if longest_stay == 0:
        st.info("No cars were parked during the analysis.")
        return

    stay_start = datetime.fromisoformat(longest_stay["start_time"]).strftime("%H:%M")
    stay_end = datetime.fromisoformat(longest_stay["end_time"]).strftime("%H:%M")

    duration = divmod(longest_stay["minutes"], 60)

    col1, col2,col3, col4 = st.columns(4)
    col1.metric(label="Longest stay", value=f"{int(duration[0])} h {int(duration[1])} min")
    col2.metric(label="Spot", value=f"#{longest_stay['spot_id']}")
    col3.metric(label="From", value=stay_start)
    col4.metric(label="To", value=stay_end)

# Prints the button that allows downloading the analysis results as a
# CSV document
def display_csv_exports(db_path, analysis_id, current_analysis):
    st.markdown("#### Export to CSV")

    periods = db.load_periods(db_path, analysis_id)

    if not periods:
        st.info("Nothing to export for this analysis.")
        return

    # list of CSV contents - header then infos
    csv_contents = []
    csv_contents.append("spot_id,start_time,end_time,minutes")

    for period in periods:
        csv_contents.append(f"{period['spot_id']},{period['start_time']},{period['end_time']},{period['minutes']:.0f}")
        
    csv_text = "\n".join(csv_contents)

    #button
    st.download_button(label="Download occupancy periods (CSV)",
                       data=csv_text,
                       file_name=f"parkvision_{current_analysis['lot']}_{current_analysis['day']}.csv",
                       mime="text/csv"
                      )