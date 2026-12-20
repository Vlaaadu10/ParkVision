## Tab: analyze one image from the dataset
from pathlib import Path
import streamlit as st
from parkvision import dataset, db, detector, spots
from parkvision.models import OCCUPIED, FREE

## Draw the single-image tab: the user pick a lot, a day and a image
## "Analyze" detect the cars, shows each spot stats and save the analysis
def render(config, model):
    st.header("Analyze one image")
    data_dir = config["dataset_path"]
    
    ## stop if there isn't any dataset folder
    if not Path(data_dir).is_dir():
        st.warning(f"Dataset folder '{data_dir}' not found. Run scripts/prepare_parking_lot.py first.")
        return
    ## choose lot, day and image
    lot = st.selectbox("Parking lot", dataset.list_existing_parking_lots(data_dir))
    day = st.selectbox("Day", dataset.list_available_days_for_lot(lot, data_dir))
    images = dataset.list_daily_images(lot, day, data_dir)
    image_path = st.select_slider("Image (time of day)", options=images,
                                  format_func=lambda p : Path(p).stem[-8:].replace("_", ":"))
    threshold = st.slider("Coverage threshold", 0.1, 0.9, config["coverage_threshold"], 0.05)

    ## If the button is pressed
    if st.button("Analyze", type="primary"):
        ## read image and spots, and detect with yolo each state + draw
        frame = dataset.load_frame(image_path)
        detections = detector.detect(model, frame["image_path"], config["min_confidence"], config["image_size"])
        results = spots.analyze_image(frame, detections, threshold)
        picture = spots.draw_spots(frame["image_path"], frame["spots"], results, detections)

        ## count the occupied spots
        occupied = sum(r["state"] == OCCUPIED for r in results)
        ## keep only the spots labeled in the dataset and the correct decision number
        labeled = [r for r in results if r["true_label"]]
        correct = sum(r["state"] == r["true_label"] for r in labeled)
        col1, col2, col3 = st.columns(3)
        col1.metric("Occupied", occupied)
        col2.metric("Free", len(results) - occupied)
        if labeled:
            col3.metric("Agrees with dataset", f"{correct / len(labeled):.0%}")

        ## shows the drawing of the spots
        st.image(picture, caption=f"{frame['lot']} | {frame['timestamp']}", width="stretch")
        analysis_id = db.save_image_analysis(config["db_path"], frame, results, config["model"])
        st.success(f"Saved as analysis #{analysis_id}")
    
    ## the history of recent analyses
    st.subheader("Recent analyses")
    st.dataframe(db.recent_analyses(config["db_path"]), width="stretch")