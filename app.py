import streamlit as st

st.title("AREO Spacing Calculator")
speed_a = st.number_input("Aircraft A Speed (Knots)")
dist_a = st.number_input("Aircraft A Distance From Waypoing (NM)")
dist_b = st.number_input("Aircraft B Distance From Waypoint (NM)")
spacing = st.number_input("Spacing Needed (NM)", value=5)
target = dist_b / ((time_a + gap) / 60)

import math


def get_atmosphere(altitude_ft):
  """Returns air density (kg/m^3) and speed of sound (m/s) for a given altitude (0 to 41,000 ft)."""
  h = altitude_ft * 0.3048  # Convert feet to meters
  if h <= 11000.0:  # Troposphere (up to ~36,089 ft)
    temp = 288.15 - 0.0065 * h
    pressure = 101325.0 * ((temp / 288.15) ** 5.25588)
  else:  # Lower Stratosphere (36,089 ft to 65,617 ft)
    temp = 216.65
    pressure = 22632.06 * math.exp(-9.80665 * (h - 11000.0) / (287.05 * temp))

  rho = pressure / (287.05 * temp)
  speed_of_sound = math.sqrt(1.4 * 287.05 * temp)
  return rho, speed_of_sound


def simulate_737_speed_change(
    altitude_ft=35000.0,
    start_speed=0.80,
    target_speed=0.74,
    speed_unit="mach",  # "mach" or "knots" (True Airspeed)
    throttle="idle",  # "idle" or "max"
    speedbrakes=False,
    pitch_deg=0.0,  # 0.0 = level, -3.0 = standard descent, +3.0 = climb
    wind_knots=0.0,  # + for tailwind, - for headwind
    mass_kg=65000.0,
):
  # 1. Aircraft Constants (Boeing 737-800)
  g = 9.80665
  weight = mass_kg * g
  wing_area = 124.6  # m^2
  aspect_ratio = 9.45
  oswald_e = 0.80
  k = 1.0 / (math.pi * aspect_ratio * oswald_e)

  # Base parasitic drag (adds drag if speedbrakes are deployed)
  cd0 = 0.020 + (0.018 if speedbrakes else 0.0)

  # 2. Environment & Unit Conversions
  rho, a_sound = get_atmosphere(altitude_ft)
  knots_to_ms = 0.514444
  wind_ms = wind_knots * knots_to_ms

  if speed_unit.lower() == "mach":
    v = start_speed * a_sound
    target_v = target_speed * a_sound
  elif speed_unit.lower() == "knots":
    v = start_speed * knots_to_ms
    target_v = target_speed * knots_to_ms
  else:
    raise ValueError("speed_unit must be 'mach' or 'knots'")

  # 3. Approximate Twin CFM56-7B26 Thrust Scaled by Air Density
  density_ratio = rho / 1.225
  if throttle.lower() == "max":
    # ~235,000 N max sea-level thrust scaled by density
    thrust = 235000.0 * (density_ratio**0.85)
  elif throttle.lower() == "idle":
    # ~10,000 N sea-level flight idle scaled by density
    thrust = 10000.0 * (density_ratio**0.75)
  else:
    raise ValueError("throttle must be 'idle' or 'max'")

  # 4. Simulation Loop
  dt = 0.01
  time = 0.0
  air_distance = 0.0
  ground_distance = 0.0
  accelerating = target_v > v

  while (v < target_v) if accelerating else (v > target_v):
    v_old = v
    q = 0.5 * rho * (v**2)
    mach = v / a_sound

    # Required Lift Coefficient & Total Drag (Parasitic + Induced + Transonic Wave Drag)
    cl = (weight * math.cos(math.radians(pitch_deg))) / (q * wing_area)
    cd_wave = 20.0 * ((mach - 0.72) ** 4) if mach > 0.72 else 0.0
    cd = cd0 + k * (cl**2) + cd_wave
    drag = q * cd * wing_area

    # Gravity force along flight path
    gravity_force = weight * math.sin(math.radians(pitch_deg))

    # Net Force & Acceleration (F = ma)
    f_net = thrust - drag - gravity_force
    accel = f_net / mass_kg

    # Stop if the plane lacks power or drag to reach the target speed
    if (accelerating and accel <= 0) or (not accelerating and accel >= 0):
      return None

    # Update velocity and trapezoidal distance
    v += accel * dt
    v_avg = 0.5 * (v_old + v)
    air_distance += v_avg * dt
    ground_distance += (v_avg + wind_ms) * dt
    time += dt

  return {
      "time_sec": time,
      "air_distance_nm": air_distance / 1852.0,
      "air_distance_km": air_distance / 1000.0,
      "ground_distance_nm": ground_distance / 1852.0,
      "ground_distance_km": ground_distance / 1000.0,
  }


# --- Example 1: Slowing down at Cruise (35,000 ft, Mach 0.80 -> 0.74, Idle, Clean) ---
res1 = simulate_737_speed_change(
    altitude_ft=35000,
    start_speed=0.80,
    target_speed=0.74,
    speed_unit="mach",
    throttle="idle",
    speedbrakes=False,
    wind_knots=-30,  # 30-knot headwind
)

print("=== Scenario 1: Cruise Deceleration (Mach 0.80 -> 0.74 at 35,000 ft) ===")
if res1:
  print(f"Time:            {res1['time_sec']:.1f} seconds")
  print(
      f"Air Distance:    {res1['air_distance_nm']:.2f} NM"
      f" ({res1['air_distance_km']:.2f} km)"
  )
  print(
      f"Ground Distance: {res1['ground_distance_nm']:.2f} NM"
      f" ({res1['ground_distance_km']:.2f} km)\n"
  )

# --- Example 2: Speeding up at Cruise (35,000 ft, Mach 0.74 -> 0.80, Max Thrust) ---
res2 = simulate_737_speed_change(
    altitude_ft=35000,
    start_speed=speed_a,
    target_speed=target,
    speed_unit="KTS",
)


  )




if st.button("Calculate"):
    time_a = ((dist_a-) / speed_a) * 60
    gap = (spacing / speed_a) * 60
    target = dist_b / ((time_a + gap) / 60)
    st.success(f"Aircraft B fly at {target:.1f} knots to maintain {spacing} NM for sequencing")
