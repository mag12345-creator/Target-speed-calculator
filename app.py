import streamlit as st

st.title("AREO Spacing Calculator")
speed_a = st.number_input("Aircraft A Speed", value=250)
dist_a = st.number_input("Aircraft A Distance", value=50)
dist_b = st.number_input("Aircraft B Distance", value=50)
spacing = st.number_input("Spacing Needed", value=5)

if st.button("Calculate"):
    time_a = (dist_a / speed_a) * 60
    gap = (spacing / speed_a) * 60
    target = dist_b / ((time_a + gap) / 60)
    st.success(f"Aircraft B slow down to {target:.1f} knots")
