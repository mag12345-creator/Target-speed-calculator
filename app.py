import streamlit as st

st.title("AREO Spacing Calculator")
speed_a = st.number_input("Aircraft A Speed (Knots)")
dist_a = st.number_input("Aircraft A Distance From Waypoing (NM)")
dist_b = st.number_input("Aircraft B Distance From Waypoint (NM)")
spacing = st.number_input("Spacing Needed (NM)", value=5)

if st.button("Calculate"):
    time_a = (dist_a / speed_a) * 60
    gap = (spacing / speed_a) * 60
    target = dist_b / ((time_a + gap) / 60)
    st.success(f"Aircraft B fly at {target:.1f} knots to maintain {spacing} NM for sequencing")
    st.success(f"Aircraft A arrive to waypoint in {time_a:.1f}, aircraft B arrive to waypoint in {time_a-gap:.1f} minutes")
