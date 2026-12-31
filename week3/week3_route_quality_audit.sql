-- SQLite baseline audit anchored on p133_routes.csv
SELECT
  COUNT(*) AS total_rows,
  COUNT(DISTINCT TRIM(route_id)) AS unique_route_ids,
  SUM(CASE WHEN route_id IS NULL OR TRIM(route_id) = '' THEN 1 ELSE 0 END) AS missing_route_id,
  SUM(CASE WHEN route_name IS NULL OR TRIM(route_name) = '' THEN 1 ELSE 0 END) AS missing_route_name
FROM p133_routes;

-- Referential coverage and outlier flags across linked graph tables
SELECT
  r.route_id,
  COUNT(rs.stop_id) AS stop_rows,
  SUM(CASE WHEN rs.stop_sequence > 1 AND rs.km_from_previous <= 0 THEN 1 ELSE 0 END) AS bad_segment_km,
  ROUND(AVG(st.delay_min), 2) AS avg_delay_min,
  SUM(CASE WHEN st.delay_min > 14.0 THEN 1 ELSE 0 END) AS trips_above_p95_delay
FROM p133_routes r
LEFT JOIN p133_route_stops rs ON TRIM(r.route_id) = TRIM(rs.route_id)
LEFT JOIN p133_segment_trips st ON TRIM(r.route_id) = TRIM(st.route_id)
GROUP BY r.route_id
ORDER BY avg_delay_min DESC;
