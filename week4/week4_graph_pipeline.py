from pathlib import Path
import networkx as nx
import pandas as pd

data_dir = Path("data/raw")
out_dir = Path("week4/outputs")
out_dir.mkdir(parents=True, exist_ok=True)

routes = pd.read_csv(data_dir / "p133_routes.csv")
stops = pd.read_csv(data_dir / "p133_stops.csv")
seq = pd.read_csv(data_dir / "p133_route_stops.csv").sort_values(["route_id", "stop_sequence"])
trips = pd.read_csv(data_dir / "p133_segment_trips.csv")

route_delay = (
    trips.groupby("route_id", as_index=False)
    .agg(
        trip_count=("trip_id", "count"),
        avg_delay_min=("delay_min", "mean"),
        median_delay_min=("delay_min", "median"),
        p95_delay_min=("delay_min", lambda s: s.quantile(0.95)),
        max_delay_min=("delay_min", "max"),
        avg_congestion=("congestion_index", "mean"),
        avg_boardings=("boardings", "mean"),
    )
    .round(2)
)
delay_lookup = route_delay.set_index("route_id").to_dict("index")

G = nx.MultiDiGraph()
edge_rows = []
for rid, grp in seq.groupby("route_id"):
    stats = delay_lookup.get(rid, {})
    for a, b in zip(grp.itertuples(), grp.iloc[1:].itertuples()):
        G.add_edge(
            a.stop_id,
            b.stop_id,
            route_id=rid,
            km=float(b.km_from_previous),
            median_delay_min=float(stats.get("median_delay_min", 0.0)),
        )
        edge_rows.append({
            "route_id": rid,
            "from_stop": a.stop_id,
            "to_stop": b.stop_id,
            "to_sequence": int(b.stop_sequence),
            "km_from_previous": float(b.km_from_previous),
            "route_median_delay_min": stats.get("median_delay_min"),
            "route_p95_delay_min": stats.get("p95_delay_min"),
        })

served_ids = set(seq["stop_id"].unique())
unserved = stops[~stops["stop_id"].isin(served_ids)].sort_values("stop_id")

simple_G = nx.DiGraph()
for u, v, data in G.edges(data=True):
    w = max(data["km"], 0.01)
    if not simple_G.has_edge(u, v) or w < simple_G[u][v]["weight"]:
        simple_G.add_edge(u, v, weight=w)
centrality = nx.betweenness_centrality(simple_G, weight="weight", normalized=True)
routes_per_stop = seq.groupby("stop_id")["route_id"].nunique().to_dict()

nodes_df = (
    stops[stops["stop_id"].isin(served_ids)]
    .assign(
        route_degree=lambda d: d["stop_id"].map(routes_per_stop).fillna(0).astype(int),
        betweenness_centrality=lambda d: d["stop_id"].map(centrality).fillna(0.0).round(4),
    )
    .sort_values(["betweenness_centrality", "route_degree"], ascending=False)
)

edges_df = pd.DataFrame(edge_rows)
route_summary = (
    routes.merge(
        seq.groupby("route_id", as_index=False).agg(
            directed_legs=("stop_sequence", lambda s: int((s > 1).sum())),
            total_km=("km_from_previous", lambda s: round(float(s.sum()), 2)),
        ),
        on="route_id",
        how="left",
    )
    .merge(route_delay, on="route_id", how="left")
    .sort_values("p95_delay_min", ascending=False)
)

kpis_df = pd.DataFrame([{
    "active_routes": int(seq["route_id"].nunique()),
    "served_stops": len(served_ids),
    "unserved_stops": len(unserved),
    "directed_legs": len(edges_df),
    "weakly_connected_components": nx.number_weakly_connected_components(G),
}])

assert kpis_df.loc[0, "active_routes"] >= 30
assert kpis_df.loc[0, "directed_legs"] == int((seq["stop_sequence"] > 1).sum())

kpis_df.to_csv(out_dir / "dashboard_kpis.csv", index=False)
nodes_df.to_csv(out_dir / "dashboard_nodes.csv", index=False)
edges_df.to_csv(out_dir / "dashboard_edges.csv", index=False)
route_summary.to_csv(out_dir / "dashboard_route_summary.csv", index=False)
unserved.to_csv(out_dir / "dashboard_unserved_stops.csv", index=False)
print(kpis_df.to_string(index=False))
