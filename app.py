import streamlit as st

st.title("AREO Spacing Calculator")
speed_a = st.number_input("Aircraft A Speed (Knots)")
dist_a = st.number_input("Aircraft A Distance From Waypoing (NM)")
dist_b = st.number_input("Aircraft B Distance From Waypoint (NM)")
spacing = st.number_input("Spacing Needed (NM)")
total_trip_length = st.number_input("Total Trip Length (NM)")

if st.button("Calculate"):
    time_a = (dist_a / speed_a) * 60
    gap = (spacing / speed_a) * 60
    target = dist_b / ((time_a + gap) / 60)
    fuel_burned_b=(time_a+gap)*13.1667
    fuel_burned_vector=((dist_b-dist_a)/320)/60*5*15.2167
    estimated_trip_burn=total_trip_length*4.5
    st.success(f"Aircraft B fly at {target:.1f} knots to maintain {spacing} NM for sequencing")
    st.success(f"Aircraft A arrive to waypoint in {time_a:.1f} minutes, aircraft B arrive to waypoint in {time_a+gap:.1f} minutes")
    st.success(f"Aircraft B saved {fuel_burned_vector-fuel_burned_b:.1f} gallons (Estimated based on 737 performance)")
    st.success(f"{((fuel_burned_vector-fuel_burned_b)/estimated_trip_burn+fuel_burned_vector)*100:.1f}% Saved")
