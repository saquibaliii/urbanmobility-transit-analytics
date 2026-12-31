from pathlib import Path
import pandas as pd
from scipy.stats import kruskal, mannwhitneyu, spearmanr

dl = Path.home() / "Downloads"
routes = pd.read_csv(dl / "p133_routes.csv")
stops = pd.read_csv(dl / "p133_stops.csv")
route_stops = pd.read_csv(dl / "p133_route_stops.csv")
trips = pd.read_csv(dl / "p133_segment_trips.csv")

print("routes:", routes["route_id"].nunique(), "unique_trips:", trips["trip_id"].nunique())

route_zones = (
    route_stops[["route_id", "stop_id"]]
    .drop_duplicates()
    .merge(stops[["stop_id", "zone"]], on="stop_id", how="inner")[["route_id", "zone"]]
    .drop_duplicates()
)
zt = trips.merge(route_zones, on="route_id", how="inner")
wknd = zt[zt["weekday"].isin(["Sat", "Sun"])]["delay_min"]
wkdy = zt[~zt["weekday"].isin(["Sat", "Sun"])]["delay_min"]
zone_groups = [g["delay_min"].values for _, g in zt.groupby("zone")]

print("mannwhitneyu:", mannwhitneyu(wkdy, wknd))
print("kruskal_zones:", kruskal(*zone_groups))
print("spearman_congestion_delay:", spearmanr(trips["congestion_index"], trips["delay_min"]))
