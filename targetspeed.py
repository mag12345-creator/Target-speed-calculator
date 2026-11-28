speed_a=float(input("Aircraft A Speed"))
distance_needed_a=float(input("Distance Needed For Aircraft A To Reach Waypoint"))
distance_needed_b=float(input("Distance For Aircraft B To Reach Waypoint"))
spacing_needed=float(input("Spacing Needed For Sequencing"))
seconds_apart_needed=(60/speed_a)*spacing_needed
seconds_away_a=(distance_needed_a/speed_a)*60
required_seconds_b=seconds_away_a+seconds_apart_needed
target_speed_b=distance_needed_b/(required_seconds_b/60)
print(f"Aircraft B fly {target_speed_b:.1f} knot to maintain {spacing_needed}NM for sequencing")
