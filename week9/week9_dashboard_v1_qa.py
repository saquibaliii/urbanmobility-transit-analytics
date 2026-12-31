from pathlib import Path
import sqlite3
import pandas as pd

dl = Path.home() / "Downloads"
con = sqlite3.connect(":memory:")
for name in ("p133_routes", "p133_stops", "p133_route_stops", "p133_segment_trips"):
    df = pd.read_csv(dl / f"{name}.csv")
    df.to_sql(name, con, if_exists="replace", index=False)

q1 = pd.read_sql_query(
    """
    SELECT
      COUNT(DISTINCT r.route_id) AS active_routes,
      COUNT(rs.stop_id) AS total_sequence_rows,
      SUM(CASE WHEN rs.stop_sequence > 1 THEN 1 ELSE 0 END) AS directed_legs
    FROM p133_routes r
    INNER JOIN p133_route_stops rs ON TRIM(r.route_id) = TRIM(rs.route_id);
    """,
    con,
)
print(q1.to_string(index=False))

trips = pd.read_csv(dl / "p133_segment_trips.csv")
appended = pd.concat([trips, trips.iloc[[0]].assign(trip_id="TEST_APPEND_001")], ignore_index=True)
assert trips["trip_id"].nunique() == 24000
assert appended["trip_id"].nunique() == 24001
print("Append refresh test passed:", trips["trip_id"].nunique(), "->", appended["trip_id"].nunique())
