from pathlib import Path
import pandas as pd

dl = Path.home() / "Downloads"
stops = pd.read_csv(dl / "p133_stops.csv")
routes = pd.read_csv(dl / "p133_routes.csv")
seq = pd.read_csv(dl / "p133_route_stops.csv")
trips = pd.read_csv(dl / "p133_segment_trips.csv")

for name, df in [("stops", stops), ("routes", routes), ("route_stops", seq), ("segment_trips", trips)]:
    assert int(df.isna().sum().sum()) == 0, f"Nulls found in {name}"
    assert int(df.duplicated().sum()) == 0, f"Duplicates found in {name}"

active_routes = int(routes["route_id"].nunique())
active_stops = int(seq["stop_id"].nunique())
unused_stops = int(stops["stop_id"].nunique()) - active_stops
legs = seq[seq["stop_sequence"] > 1]

assert active_routes == 34 and active_stops == 83 and unused_stops == 7
assert len(legs) == 306 and int(trips["trip_id"].nunique()) == 24000

pct_over_p95 = round(100 * (trips["delay_min"] > 14.0).mean(), 2)
pct_over_q3_km = round(100 * (legs["km_from_previous"] > 1.92).mean(), 2)
pct_over_q3_load = round(100 * (trips["boardings"] >= 59).mean(), 2)
print(f"OK | routes={active_routes} active_stops={active_stops} unused={unused_stops} legs={len(legs)} trips={len(trips)}")
print(f"Exposure | delay>14m: {pct_over_p95}% | leg>1.92km: {pct_over_q3_km}% | boardings>=59: {pct_over_q3_load}%")
