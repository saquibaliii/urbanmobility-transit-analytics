from pathlib import Path
import pandas as pd

data_dir = Path("data/raw")
out_dir = Path("week5/outputs")
out_dir.mkdir(parents=True, exist_ok=True)

stops = pd.read_csv(data_dir / "p133_stops.csv")
route_stops = pd.read_csv(data_dir / "p133_route_stops.csv")
trips = pd.read_csv(data_dir / "p133_segment_trips.csv")

assert stops["stop_id"].nunique() == 90 and int(stops.isna().sum().sum()) == 0
active_ids = set(route_stops["stop_id"].unique())
route_zones = (
    route_stops[route_stops["stop_id"].isin(active_ids)][["route_id", "stop_id"]]
    .drop_duplicates()
    .merge(stops[["stop_id", "zone"]], on="stop_id", how="inner")[["route_id", "zone"]]
    .drop_duplicates()
)

zone_trips = trips.merge(route_zones, on="route_id", how="inner")
zone_trips["day_type"] = zone_trips["weekday"].isin(["Sat", "Sun"]).map({True: "weekend", False: "weekday"})

summary = (
    zone_trips.groupby(["day_type", "zone", "hour"], as_index=False)
    .agg(
        trip_count=("trip_id", "count"),
        median_delay_min=("delay_min", "median"),
        p95_delay_min=("delay_min", lambda s: s.quantile(0.95)),
        mean_congestion=("congestion_index", "mean"),
        mean_boardings=("boardings", "mean"),
    )
    .round(2)
)
summary.to_csv(out_dir / "zone_hour_delay_heatmap.csv", index=False)
print(summary.head(10).to_string(index=False))
