## Shows the accuracy of occupied spots, comparing the models decisions with the real dataset
import pandas as pd
import streamlit as st

from parkvision import db, evaluation
THRESHOLDS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]

## Draw the evaluation tab, picking a saved analysis and show its metrics
def render(config):
    st.header("Evaluation")

    ## choose one of the saved analyses
    analyses = db.recent_analyses(config["db_path"], limit=50)
    if not analyses:
        st.info("No saved analyses yet. Analyze an image or a day first.")
        return
    labels = {a["id"]: f"#{a['id']} | {a['lot']} | {a['day']} | {a['total']} results"
              for a in analyses}
    analysis_id = st.selectbox("Analysis", list(labels), format_func=lambda i: labels[i])

    ## read the results back from the database
    results = db.load_spot_results(config["db_path"], analysis_id)
    threshold = st.slider("Coverage threshold", 0.1, 0.9, config["coverage_threshold"], 0.05,
                          key="eval_threshold")
    counts = evaluation.confusion_counts(evaluation.apply_threshold(results, threshold))
    metrics = evaluation.compute_metrics(counts)

    if sum(counts.values()) == 0:
        st.warning("This analysis has no labeled spots, so it cannot be evaluated.")
        return

    ## the four metrics side by side
    cols = st.columns(4)
    for col, name in zip(cols, ["accuracy", "precision", "recall", "f1"]):
        col.metric(name.capitalize(), f"{metrics[name]:.1%}")

    ## confusion matrix in which: rows = real state, columns = app decision
    st.subheader("Confusion matrix")
    matrix = pd.DataFrame(
        [[counts["tp"], counts["fn"]], [counts["fp"], counts["tn"]]],
        index=["Really occupied", "Really free"],
        columns=["App: occupied", "App: free"],
    )
    st.table(matrix)

    ## Pick the best metrics of the thresholds
    st.subheader("Metrics by threshold")
    sweep = pd.DataFrame(evaluation.threshold_sweep(results, THRESHOLDS)).set_index("threshold")
    st.line_chart(sweep[["accuracy", "precision", "recall", "f1"]])
    best = sweep["f1"].idxmax()
    st.success(f"Best threshold by F1: {best} (F1 = {sweep.loc[best, 'f1']:.1%})")
    st.dataframe(sweep, width="stretch")