import streamlit as st
import math
import requests
import pandas as pd

st.set_page_config(page_title="AREO Live", layout="wide")
st.title("AREO Speed Calculator - LIVE")
st.subheader("Live sequencing from OpenSky + STAR route distance")

# ============================================
# PART 1: YOUR EXISTING CODE - DO NOT CHANGE
# ============================================
def your_existing_areo_calculator(speed_a, targ_alt, dist_a, altitude_a, dist_b, altitude_b, spacing, total_trip_length):
    dist_a_hyp = (dist_a**2) + ((altitude_a/6076 - targ_alt/6076)**2)
    dist_a_act = math.sqrt(dist_a_hyp)
    time_a = (dist_a_act / speed_a) * 60
    vector_slot = (dist_b - dist_a) / spacing
    vector_slot_actual = round(vector_slot)
    if vector_slot_actual == 0:
        vector_slot_actual = 1
    ideal_dist_b = dist_a + vector_slot_actual * spacing
    slot_accuracy = abs(dist_b - ideal_dist_b)
    vectoring_needed = slot_accuracy * 5
    while True:
        gap = (vector_slot_actual * spacing / speed_a) * 60
        dist_b_hyp = (dist_b)**2 + ((altitude_b/6076 - targ_alt/6076)**2)
        dist_b_act = math.sqrt(dist_b_hyp)
        target = dist_b_act / ((time_a + gap) / 60)
        if target > 453:
            vector_slot_actual = vector_slot_actual + 1
            continue
        else:
            break
    fuel_burned_vector = vectoring_needed * 13.1667
    estimated_trip_burn = total_trip_length / 395 * 13.1667 * 60
    required_fpm_b = (altitude_b - targ_alt) / (time_a + gap)
    return {
        'target_speed': target,
        'slots_behind': vector_slot_actual,
        'time_a': time_a,
        'time_b': time_a + gap,
        'fuel_saved': fuel_burned_vector,
        'pct_saved': ((fuel_burned_vector) / (estimated_trip_burn + (gap*13.1667))) * 100,
        'required_fpm': required_fpm_b
    }

# ============================================
# PART 2: NEW CODE - LIVE DATA + SORTING
# ============================================
R = 3440.065

def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(a))

STARS = {
    "OLM_ARRIVAL (from South)": [
        (47.15, -122.95),
        (47.30, -122.70),
        (47.769, -122.402),
    ],
    "PAE_ARRIVAL (from North)": [
        (47.90, -122.30),
        (47.85, -122.35),
        (47.769, -122.402),
    ]
}

def route_distance_to_grify(plane_lat, plane_lon, star_waypoints):
    closest_idx = 0
    closest_dist = 9999
    for i, (wlat, wlon) in enumerate(star_waypoints):
        d = haversine(plane_lat, plane_lon, wlat, wlon)
        if d < closest_dist:
            closest_dist = d
            closest_idx = i
    total = closest_dist
    for i in range(closest_idx, len(star_waypoints)-1):
        total += haversine(star_waypoints[i][0], star_waypoints[i][1],
                           star_waypoints[i+1][0], star_waypoints[i+1][1])
    return total

# ============================================
# PART 3: STREAMLIT UI
# ============================================
col1, col2, col3, col4 = st.columns(4)
with col1:
    star_name = st.selectbox("STAR", list(STARS.keys()))
with col2:
    spacing = st.number_input("Spacing Needed (NM)", value=5.0, min_value=1.0)
with col3:
    targ_alt = st.number_input("Target Alt at GRIFY (ft)", value=10000)
with col4:
    total_trip = st.number_input("Total Trip Length (NM)", value=400.0)

max_dist = st.slider("Only show planes within X NM of STAR entry", 10, 150, 80)
auto_refresh = st.checkbox("Auto-refresh every 30s", value=False)

if st.button("Get Live Traffic & Sequence", type="primary") or auto_refresh:
    star = STARS[star_name]
    first_lat, first_lon = star[0]

    try:
        url = "https://opensky-network.org/api/states/all?lamin=45&lamax=49&lomin=-124&lomax=-117"
        data = requests.get(url, timeout=10).json()
    except Exception as e:
        st.error(f"Could not fetch OpenSky: {e}")
        st.stop()

    planes = []
    for s in data['states'] or []:
        if not s[1] or not s[5] or not s[6] or not s[9]:
            continue
        lat, lon = s[6], s[5]
        alt_ft = s[7]*3.28084 if s[7] else 0
        speed_kts = s[9]*1.94384 if s[9] else 0
        # Filter: only airborne, moving
        if alt_ft < 1000 or speed_kts < 80:
            continue
        dist_to_first = haversine(lat, lon, first_lat, first_lon)
        if dist_to_first > max_dist:
            continue
        route_dist = route_distance_to_grify(lat, lon, star)
        planes.append({
            'callsign': s[1].strip(),
            'lat': lat, 'lon': lon,
            'alt_ft': alt_ft, 'speed_kts': speed_kts,
            'dist_to_first': dist_to_first,
            'route_dist': route_dist
        })

    # SORT BY DISTANCE TO FIRST WAYPOINT - as you said
    planes.sort(key=lambda x: x['dist_to_first'])

    if len(planes) == 0:
        st.warning("No planes found near that STAR entry right now. Try increasing distance or switching STAR.")
        st.stop()

    st.success(f"Found {len(planes)} aircraft near {star_name} entry")

    # Show sorted table
    st.subheader("Sorted by Distance to First Waypoint")
    df_planes = pd.DataFrame([{
        'Rank': i+1,
        'Callsign': p['callsign'],
        'Dist to First WP (NM)': round(p['dist_to_first'], 1),
        'Route Dist to GRIFY (NM)': round(p['route_dist'], 1),
        'Alt (ft)': int(p['alt_ft']),
        'Speed (kts)': int(p['speed_kts'])
    } for i, p in enumerate(planes)])
    st.dataframe(df_planes, use_container_width=True)

    # Run your calculator on each pair
    st.subheader("AREO Sequencing Results")
    results = []
    for i in range(len(planes)-1):
        A = planes[i]
        B = planes[i+1]
        # Need A to be closer to GRIFY than B, otherwise skip
        if A['route_dist'] > B['route_dist']:
            continue
        res = your_existing_areo_calculator(
            speed_a=A['speed_kts'],
            targ_alt=targ_alt,
            dist_a=A['route_dist'],
            altitude_a=A['alt_ft'],
            dist_b=B['route_dist'],
            altitude_b=B['alt_ft'],
            spacing=spacing,
            total_trip_length=total_trip
        )
        results.append({
            'Follower': B['callsign'],
            'Leader': A['callsign'],
            'Fly At (kts)': int(res['target_speed']),
            'Slots Behind': res['slots_behind'],
            'Leader ETA (min)': round(res['time_a'], 1),
            'Follower ETA (min)': round(res['time_b'], 1),
            'Fuel Saved (gal)': round(res['fuel_saved'], 1),
            '% Saved': round(res['pct_saved'], 1),
            'Req FPM': int(res['required_fpm'])
        })

    if results:
        df = pd.DataFrame(results)
        st.dataframe(df, use_container_width=True)
        # Highlight first one as the main instruction
        r = results[0]
        st.success(f"{r['Follower']} fly at {r['Fly At (kts)']} knots to maintain {spacing} NM spacing, {r['Slots Behind']} slots behind {r['Leader']}")
    else:
        st.info("Planes are not in order to sequence (leader further than follower). Try another STAR.")

st.caption("Live data: OpenSky Network | Route distance = to next STAR waypoint + remaining STAR legs to GRIFY | Your original AREO math unchanged")
