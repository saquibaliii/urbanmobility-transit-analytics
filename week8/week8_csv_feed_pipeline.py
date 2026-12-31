import json
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

dl = Path.home() / "Downloads"
repo = Path(r"C:\Users\Mohammed Hashim\OneDrive\Documents\Desktop\urbanmobility-transit-analytics")
out_dir = repo / "week8" / "outputs"
out_dir.mkdir(parents=True, exist_ok=True)

stops = pd.read_csv(dl / "p133_stops.csv")
routes = pd.read_csv(dl / "p133_routes.csv")
seq = pd.read_csv(dl / "p133_route_stops.csv")
trips = pd.read_csv(dl / "p133_segment_trips.csv")

for df in (stops, routes, seq, trips):
    for col in ("stop_id", "route_id"):
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

assert stops["stop_id"].nunique() == 90 and int(stops.isna().sum().sum()) == 0
assert stops["latitude"].between(18.45, 18.58).all()
assert stops["longitude"].between(73.80, 73.92).all()

overlap = seq.groupby("stop_id")["route_id"].nunique().to_dict()
stops_feed = stops.assign(
    route_overlap=lambda d: d["stop_id"].map(overlap).fillna(0).astype(int),
    is_active=lambda d: d["route_overlap"] > 0,
).sort_values("stop_id")
stops_feed.to_csv(out_dir / "dashboard_feed_stops.csv", index=False)

features = [
    {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [float(r.longitude), float(r.latitude)]},
        "properties": {
            "stop_id": r.stop_id,
            "stop_name": r.stop_name,
            "zone": r.zone,
            "route_overlap": int(r.route_overlap),
            "is_active": bool(r.is_active),
        },
    }
    for r in stops_feed.itertuples()
]
(out_dir / "gis_stops_feed.geojson").write_text(
    json.dumps({"type": "FeatureCollection", "features": features}, indent=2),
    encoding="utf-8",
)

kpis = pd.DataFrame([{
    "total_stops": int(stops_feed["stop_id"].nunique()),
    "active_stops": int(stops_feed["is_active"].sum()),
    "unused_stops": int((~stops_feed["is_active"]).sum()),
    "active_routes": int(routes["route_id"].nunique()),
    "unique_trips": int(trips["trip_id"].nunique()),
    "median_delay_min": round(float(trips["delay_min"].median()), 2),
    "p95_delay_min": round(float(trips["delay_min"].quantile(0.95)), 2),
    "mean_congestion": round(float(trips["congestion_index"].mean()), 2),
    "mean_boardings": round(float(trips["boardings"].mean()), 2),
}])
kpis.to_csv(out_dir / "dashboard_feed_kpis.csv", index=False)

fig, ax = plt.subplots(figsize=(8.2, 4.8))
active = stops_feed[stops_feed["is_active"]]
unused = stops_feed[~stops_feed["is_active"]]
ax.scatter(active["longitude"], active["latitude"], s=25 + active["route_overlap"] * 18,
           c="#0f4c81", alpha=0.8, label=f"Active stops ({len(active)})")
ax.scatter(unused["longitude"], unused["latitude"], s=55, marker="x",
           c="#b91c1c", label=f"Unused stops ({len(unused)})")
ax.set_title("Q: Where do active vs. unused stops sit inside the WGS84 feed bounds?\nKey number: 90 stops (83 active, 7 unused) | 30 lat x 9 lon lattice", fontsize=9.8)
ax.set_xlabel("Longitude (73.80 - 73.92)")
ax.set_ylabel("Latitude (18.45 - 18.58)")
ax.legend()
fig.tight_layout()
fig.savefig(out_dir / "gis_stop_grid_map.png", dpi=150)
plt.close(fig)

nb = {
    "cells": [
        {"cell_type": "markdown", "metadata": {}, "source": [
            "# Week 8 — Dashboard Updates from CSV Feed (GIS Layer)\n\n",
            "![GIS Stop Lattice](outputs/gis_stop_grid_map.png)\n"
        ]},
        {"cell_type": "code", "execution_count": 1, "metadata": {}, "outputs": [], "source": [
            "import pandas as pd\n",
            "pd.read_csv('outputs/dashboard_feed_kpis.csv')\n"
        ]}
    ],
    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
    "nbformat": 4,
    "nbformat_minor": 5
}
(repo / "week8" / "week8_csv_feed_gis.ipynb").write_text(json.dumps(nb, indent=2), encoding="utf-8")
print(kpis.to_string(index=False))
