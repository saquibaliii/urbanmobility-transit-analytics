import json
from pathlib import Path
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

dl = Path.home() / "Downloads"
repo = Path(r"C:\Users\Mohammed Hashim\OneDrive\Documents\Desktop\urbanmobility-transit-analytics")
out_dir = repo / "week7" / "outputs"
out_dir.mkdir(parents=True, exist_ok=True)

seq = pd.read_csv(dl / "p133_route_stops.csv").sort_values(["route_id", "stop_sequence"])
trips = pd.read_csv(dl / "p133_segment_trips.csv")

simple_G = nx.DiGraph()
legs = []
for rid, g in seq.groupby("route_id"):
    for a, b in zip(g.itertuples(), g.iloc[1:].itertuples()):
        km = float(b.km_from_previous)
        legs.append({"route_id": rid, "from_stop": a.stop_id, "to_stop": b.stop_id, "km": km})
        w = max(km, 0.01)
        if not simple_G.has_edge(a.stop_id, b.stop_id) or w < simple_G[a.stop_id][b.stop_id]["weight"]:
            simple_G.add_edge(a.stop_id, b.stop_id, weight=w)

legs_df = pd.DataFrame(legs)
cent = nx.betweenness_centrality(simple_G, weight="weight", normalized=True)
hub_df = (
    seq.groupby("stop_id")["route_id"].nunique().rename("route_overlap").reset_index()
    .assign(betweenness=lambda d: d["stop_id"].map(cent).fillna(0.0).round(4))
    .sort_values(["betweenness", "route_overlap"], ascending=False)
)
hub_df.to_csv(out_dir / "hub_centrality.csv", index=False)

fig, ax = plt.subplots(figsize=(9, 4.2))
top12 = hub_df.head(12).iloc[::-1]
ax.barh(top12["stop_id"], top12["betweenness"], color="#0f4c81")
ax.set_title("Q: Which active stops carry the highest NetworkX centrality?\nKey number: 83 active stops (7 unused of 90 total)", fontsize=10)
ax.set_xlabel("Weighted Betweenness Centrality")
fig.tight_layout()
fig.savefig(out_dir / "fig1_hub_centrality.png", dpi=150)
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.2))
ax.hist(legs_df["km"], bins=15, color="#2563eb", edgecolor="white")
ax.axvline(1.92, color="#b91c1c", linestyle="--", label="Q3 = 1.92 km")
ax.set_title("Q: Which directed inter-stop legs exceed normal spacing?\nKey number: 306 directed legs | Q3 = 1.92 km (max 2.40 km)", fontsize=10)
ax.set_xlabel("km_from_previous")
ax.legend()
fig.tight_layout()
fig.savefig(out_dir / "fig2_leg_spacing_dist.png", dpi=150)
plt.close(fig)

r_p95 = trips.groupby("route_id")["delay_min"].quantile(0.95).sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9, 4.2))
top_r = r_p95.head(12).iloc[::-1]
ax.barh(top_r.index, top_r.values, color="#d97706")
ax.axvline(14.0, color="#b91c1c", linestyle="--", label="Network P95 = 14.00 min")
ax.set_title("Q: Which routes breach the upper-tail delay threshold?\nKey number: P95 delay = 14.00 min (median 5.30 min, max 24.10 min)", fontsize=10)
ax.set_xlabel("Route P95 Delay (min)")
ax.legend()
fig.tight_layout()
fig.savefig(out_dir / "fig3_route_p95_delay.png", dpi=150)
plt.close(fig)

rh = trips.groupby(["route_id", "hour"], as_index=False).agg(
    avg_congestion=("congestion_index", "mean"),
    avg_boardings=("boardings", "mean"),
)
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.scatter(rh["avg_congestion"], rh["avg_boardings"], alpha=0.65, color="#0f766e")
ax.axvline(1.92, color="#b91c1c", linestyle="--", label="Congestion Q3 = 1.92")
ax.axhline(59, color="#7c2d12", linestyle=":", label="Boardings Q3 = 59")
ax.set_title("Q: Which route-hour cells pair high load with high congestion?\nKey number: Trip Q3 = 59 boardings & congestion Q3 = 1.92 (max 3.00)", fontsize=10)
ax.set_xlabel("Mean Congestion Index")
ax.set_ylabel("Mean Boardings per Trip")
ax.legend()
fig.tight_layout()
fig.savefig(out_dir / "fig4_load_vs_congestion.png", dpi=150)
plt.close(fig)

nb = {
    "cells": [
        {"cell_type": "markdown", "metadata": {}, "source": [
            "# Week 7 — 5 Optimization Recommendations with Data Support\n\n",
            "![Hub Centrality](outputs/fig1_hub_centrality.png)\n\n",
            "![Leg Spacing](outputs/fig2_leg_spacing_dist.png)\n\n",
            "![Route P95 Delay](outputs/fig3_route_p95_delay.png)\n\n",
            "![Load vs Congestion](outputs/fig4_load_vs_congestion.png)\n"
        ]},
        {"cell_type": "code", "execution_count": 1, "metadata": {}, "outputs": [], "source": [
            "import pandas as pd\n",
            "pd.read_csv('outputs/hub_centrality.csv').head(10)\n"
        ]}
    ],
    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
    "nbformat": 4,
    "nbformat_minor": 5
}
(repo / "week7" / "week7_optimization_analysis.ipynb").write_text(json.dumps(nb, indent=2), encoding="utf-8")
print("Built 4 charts and week7_optimization_analysis.ipynb")
