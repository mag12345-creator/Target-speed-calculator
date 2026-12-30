import streamlit as st
import math

st.title("AREO Speed Calculator")
a_star=
st.subheader("Aircraft A must be closer to waypoint than aircraft B")
speed_a = st.number_input("Aircraft A Cruising Speed (Knots)")
targ_alt=st.number_input("Target Altitude At Waypoint")
dist_a = st.number_input("Aircraft A Distance From STAR (NM)")
altitude_a=st.number_input("Aircraft A Cruising Altitude")
dist_b = st.number_input("Aircraft B Distance From Waypoint (NM)")
altitude_b=st.number_input("Aircraft B Cruising Altitude")
spacing = st.number_input("Spacing Needed (NM)")
total_trip_length = st.number_input("Total Trip Length (NM)")
if dist_a > dist_b:
    st.warning("Aircraft A must be closest to waypoint")
    
if st.button("Calculate"):
    if speed_a==0:
        st.warning("Speed Must Be Greater Than Zero")
    dist_a_hyp=(dist_a**2)+((altitude_a/6076-targ_alt/6076)**2)
    dist_a_act=math.sqrt(dist_a_hyp)
    time_a = ( dist_a_act/ speed_a) * 60
    vector_slot =(dist_b-dist_a)/spacing
    vector_slot_actual=round(vector_slot)
    if vector_slot_actual==0:
        vector_slot_actual=1
    ideal_dist_b = dist_a + vector_slot_actual * spacing
    slot_accuracy = abs(dist_b - ideal_dist_b)
    vectoring_needed=slot_accuracy*5
    while True:
        gap = (vector_slot_actual*spacing / speed_a) * 60
        dist_b_hyp=(dist_b)**2+((altitude_b/6076-targ_alt/6076)**2)
        dist_b_act=math.sqrt(dist_b_hyp)
        target = dist_b_act / ((time_a + gap) / 60)
        if target > 453:
            vector_slot_actual = vector_slot_actual + 1
            continue
        else:
            break
    fuel_burned_b=(time_a+gap)*13.1667
    fuel_burned_vector=vectoring_needed*13.1667
    estimated_trip_burn=total_trip_length/395*13.1667*60
    required_fpm_b=(altitude_b-targ_alt)/(time_a+gap)
    st.success(f"Aircraft B fly at {target:.0f} knots to maintain {spacing} NM for sequencing; {vector_slot_actual} slots behind aircraft A")
    st.success(f"Aircraft A arrive to waypoint in {time_a:.1f} minutes, aircraft B arrive to waypoint in {time_a+gap:.1f} minutes")
    st.success(f"Aircraft B saved {fuel_burned_vector:.1f} gallons (Estimated based on B737 performance)")
    st.success(f"{((fuel_burned_vector)/(estimated_trip_burn+(gap*13.1667)))*100:.1f}% Saved")
    st.success(f"Required FPM: {required_fpm_b:,.0f}FPM")
