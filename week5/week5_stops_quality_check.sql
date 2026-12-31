-- Baseline stop quality & zone coverage check on p133_stops.csv
SELECT
  zone,
  COUNT(*) AS stop_count,
  ROUND(MIN(latitude), 2) AS min_lat,
  ROUND(MAX(latitude), 2) AS max_lat,
  ROUND(MIN(longitude), 2) AS min_lon,
  ROUND(MAX(longitude), 2) AS max_lon
FROM p133_stops
GROUP BY zone
ORDER BY zone;
