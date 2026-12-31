-- Reconcile active routes and directed route legs anchored on p133_routes.csv
SELECT
  COUNT(DISTINCT r.route_id) AS active_routes,
  COUNT(rs.stop_id) AS total_sequence_rows,
  SUM(CASE WHEN rs.stop_sequence > 1 THEN 1 ELSE 0 END) AS directed_legs,
  SUM(CASE WHEN rs.stop_sequence = 1 THEN 1 ELSE 0 END) AS origin_rows
FROM p133_routes r
INNER JOIN p133_route_stops rs ON TRIM(r.route_id) = TRIM(rs.route_id);

-- Verify trip count and unique feed dates scoped strictly to p133_routes
SELECT
  COUNT(DISTINCT st.trip_id) AS unique_trips,
  COUNT(DISTINCT st.trip_date) AS feed_dates,
  ROUND(AVG(st.delay_min), 2) AS avg_delay_min,
  ROUND(MAX(st.delay_min), 2) AS max_delay_min
FROM p133_routes r
INNER JOIN p133_segment_trips st ON TRIM(r.route_id) = TRIM(st.route_id);
