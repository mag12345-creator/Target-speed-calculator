import streamlit as st
import requests
url = "https://data.vatsim.net/v3/vatsim-data.json"
response= requests.get(url)
data=response.json()
tail=st.text_input("Aircraft Callsign")
for pilot in data["pilots"]:
    if pilot["callsign"]==tail:
        st.write(f"Info: {pilot["flight_plan"]}")
        # Get current position + arrival airport
lat1 = pilot["latitude"]
lon1 = pilot["longitude"]
arrival = pilot["flight_plan"]["arrival"]

# LMML coords - Malta Airport
# We will make this automatic for ANY airport next
if arrival == "LMML":
    lat2 = 35.8575
    lon2 = 14.4775
    # Haversine - distance on a ball
    R = 3440.065 # earth radius in nm
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    dist = 2 * R * math.asin(math.sqrt(a))
    st.write(f"Distance left to {arrival}: {dist:.0f} nm")
st.write("checked VATSIM")
st.title("AREO Speed Calculator")
st.subheader("Aircraft A must be closer to waypoint than aircraft B")
speed_a = st.number_input("Aircraft A Speed (Knots)")
dist_a = st.number_input("Aircraft A Distance From Waypoint (NM)")
dist_b = st.number_input("Aircraft B Distance From Waypoint (NM)")
spacing = st.number_input("Spacing Needed (NM)")
total_trip_length = st.number_input("Total Trip Length (NM)")
if dist_a > dist_b:
    print("Aircraft A must be closest to waypoint")
    
if st.button("Calculate"):
    time_a = (dist_a / speed_a) * 60
    gap = (spacing / speed_a) * 60
    target = dist_b / ((time_a + gap) / 60)
    fuel_burned_b=(time_a+gap)*13.1667
    fuel_burned_vector=((dist_b-dist_a-spacing)/210*60*15)
    estimated_trip_burn=total_trip_length/395*13.1667*60
    st.success(f"Aircraft B fly at {target:.1f} knots to maintain {spacing} NM for sequencing")
    st.success(f"Aircraft A arrive to waypoint in {time_a:.1f} minutes, aircraft B arrive to waypoint in {time_a+gap:.1f} minutes")
    st.success(f"Aircraft B saved {fuel_burned_vector:.1f} gallons (Estimated based on B737 performance)")
    st.success(f"{((fuel_burned_vector)/(estimated_trip_burn+(gap*13.1667)))*100:.1f}% Saved")
