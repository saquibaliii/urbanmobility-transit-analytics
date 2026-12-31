-- Reconcile headline graph counts against raw p133_* tables
SELECT
  COUNT(DISTINCT route_id) AS routes,
  COUNT(DISTINCT stop_id) AS served_stops,
  COUNT(*) AS total_sequence_rows,
  SUM(CASE WHEN stop_sequence = 1 THEN 1 ELSE 0 END) AS origin_rows,
  SUM(CASE WHEN stop_sequence > 1 THEN 1 ELSE 0 END) AS directed_legs
FROM p133_route_stops;

-- Isolate the 7 master stops absent from p133_route_stops
SELECT s.stop_id, s.stop_name, s.zone
FROM p133_stops s
LEFT JOIN p133_route_stops rs ON TRIM(s.stop_id) = TRIM(rs.stop_id)
WHERE rs.stop_id IS NULL
ORDER BY s.stop_id;

-- Route-level leg count, total km, and segment delay summary
SELECT
  rs.route_id,
  SUM(CASE WHEN rs.stop_sequence > 1 THEN 1 ELSE 0 END) AS directed_legs,
  ROUND(SUM(rs.km_from_previous), 2) AS total_km,
  ROUND(AVG(st.delay_min), 2) AS avg_delay_min,
  ROUND(MAX(st.delay_min), 2) AS max_delay_min
FROM p133_route_stops rs
LEFT JOIN p133_segment_trips st ON TRIM(rs.route_id) = TRIM(st.route_id)
GROUP BY rs.route_id
ORDER BY avg_delay_min DESC;
