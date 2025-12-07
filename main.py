import streamlit as st
from lumen.biosensor import BioSensorEngine
from lumen.digital_twin import DigitalTwin

st.title("Lumen — Illuminate Intelligently.")

sensor = BioSensorEngine()
twin = DigitalTwin()

scroll = st.slider("Scroll Speed", min_value=0, max_value=2000, value=500)
click = st.slider("Click Delay (ms)", min_value=0, max_value=600, value=200)

state = sensor.detect_state(scroll, click)
twin.update(state)

st.subheader("Digital Twin State")
st.json({
    "Fatigue Level": twin.fatigue,
    "Knowledge Growth": twin.knowledge,
})
