## ParkVision: entry point for the app
## (run with: streamlit run app.py)
import streamlit as st

from parkvision.db import init_db
from parkvision.detector import load_model
from parkvision.models import load_config
from parkvision.tabs import single
from parkvision.tabs import day
from parkvision.tabs import evaluation as evaluation_tab

st.set_page_config(page_title="ParkVision", layout="wide")
config = load_config()
init_db(config["db_path"])

## Load YOLO
@st.cache_resource
def get_model():
    return load_model(config)

model = get_model()

## The page tatle and the 3 tabs that will be on the main page 
st.title("ParkVision")
tab_single, tab_day, tab_eval = st.tabs(["Single image", "Day analysis", "Evaluation"])
with tab_single:
    single.render(config, model)
with tab_day:
    day.render(config, model)
with tab_eval:
    evaluation_tab.render(config)
