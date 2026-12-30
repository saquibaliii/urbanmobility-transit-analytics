# UrbanMobility Transit Analytics — Week 2 Deliverable

**Client:** UrbanMobility Transit Analytics (Smart City Consulting, Bengaluru)
**Scope:** Two-metro-city transit analytics platform covering ridership, delay, congestion, and graph-based route optimization for transport planners.

## Part 1: Approach Note

### 1. Data Ingestion, Validation, and Cleaning
All eight provided files (`p133_stops.csv`, `p133_routes.csv`, `p133_route_stops.csv`, `p133_segment_trips.csv`, `p133_data_dictionary.md`, `da_bus_routes.csv`, `da_ridership_data.csv`, and `da_journey_times.csv`) are audited in Python 3.11 (`pandas`, `numpy`) and cross-checked in SQLite before modeling. Route and stop keys are standardized across the `p133_*` and `da_*` tables, journey durations are normalized to minutes, and extreme timing outliers are flagged via interquartile range (IQR) rather than overwritten. Structural gaps, missing IDs, and missing coordinates stay null, while isolated single-interval numeric gaps use route-hour or route-weekday medians with `is_imputed = True`.

### 2. Graph-Based Route Analysis (30+ Routes)
Using `networkx`, ordered stop sequences in `p133_route_stops.csv` and stop metadata in `p133_stops.csv` are modeled as a directed multigraph (`nx.MultiDiGraph`) spanning 30+ distinct routes across both cities. Nodes represent transit stops (linked by transfer edges where routes share a stop or walking radius), and directed edges store scheduled duration, median actual duration, median delay from `p133_segment_trips.csv`, and passenger load from `da_ridership_data.csv`. Weighted shortest-path queries, edge betweenness centrality, and delay propagation ratios pinpoint shared corridors where delays ripple across routes.

### 3. Delay Pattern Heatmap
Segment-level and corridor-level delay metrics (`actual_duration - scheduled_duration`, plus delay percentage relative to schedule) are aggregated by route and hour of day (weekday vs. weekend) in `pandas` and plotted with `seaborn` and `plotly`. Raw un-imputed rows power primary delay rates so imputation never hides peak bottlenecks, using a fixed diverging color scale in minutes.

### 4. Five Optimization Recommendations with Data Support
Graph centrality, delay heatmaps, and ridership tables combine into five prioritized interventions (schedule buffer adjustments, short-turn or express branching on congested segments, transfer-stop pacing, and frequency reallocation). Each recommendation lists affected route IDs and stop pairs, baseline delay and ridership figures, expected impact range with assumptions, and operator trade-offs.

### 5. CSV-Fed Dashboard and Mock Stakeholder Presentation
Clean summary tables exported from Python feed an interactive dashboard in Google Looker Studio (via Google Sheets/CSV connector) or Tableau Public so planners can inspect route KPIs, delay heatmaps, and bottleneck stops without editing code. A refresh test appending sample rows confirms automated updates without broken column mappings, closing with a stakeholder walkthrough for both metro cities.

## Part 2: Delivery Risks and Open Questions

### Delivery Risks
- **Schema or ID mismatch (`p133_*` vs. `da_*`):** Standardize ID casing/whitespace, verify row counts before and after every join, and log unmatched keys in an exception table.
- **Mixing data across two metro cities:** Partition graph construction and baseline KPIs by city identifier before building any cross-city summary view.
- **Missing or out-of-bounds stop coordinates (`p133_stops.csv`):** Keep invalid coordinates un-imputed, exclude them from map layers only, and retain them in tabular route delay totals.
- **Zero vs. null ambiguity (`da_ridership_data.csv`):** Separate true zero-boarding intervals from missing feed windows and flag all median-imputed cells with `is_imputed`.
- **Unweighted or disconnected graph components:** Validate connected components per city, enforce positive minute weights, and document isolated feeder routes explicitly.
- **Manual or broken CSV refresh in the dashboard:** Lock output column names and date formats in the pipeline and run an end-to-end append test before Week 9 review.

### Open Questions for the Stakeholder
1. Should the 30+ analyzed routes be balanced across both metro cities, and do both share identical peak windows and delay thresholds (e.g., 5 vs. 10 minutes late)?
2. Where `p133_routes.csv` and `da_bus_routes.csv` disagree on route names, active status, or service type, which file is the system of record?
3. What maximum walking distance or transfer wait penalty should connect nearby stops across different routes in the `networkx` graph?
4. How often will the live CSV feed update in production (hourly, daily, or weekly), and do government hosting rules restrict public tools like Tableau Public?
5. When proposing the five route optimizations, are fleet size, driver shift limits, and minimum stop-coverage mandates fixed constraints or open to reallocation?
