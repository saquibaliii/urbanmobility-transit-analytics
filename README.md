# UrbanMobility Transit Analytics

12-week transit analytics project analyzing ridership, delay, congestion, and graph-based route optimization across the `p133_*` intra-city network.

## Folders & Run Commands
- `week1/` — Stakeholder brief, data inventory PDF, and `audit_completeness.py`
- `week2/` — EDA summary, technical approach note, delivery risks, and open questions
- `week3/` — SQLite route data-quality note (`week3_route_quality_audit.sql`) and checklist
- `week4/` — Graph validation PDF, `week4_reconciliation.sql`, and `week4_graph_pipeline.py`
- `week5/` — Delay pattern heatmap plan PDF, `week5_stops_quality_check.sql`, and `week5_delay_heatmap_prep.py`

```bash
pip install pandas networkx
python week4/week4_graph_pipeline.py
python week5/week5_delay_heatmap_prep.py
```

- week6/ — Deep-dive validation PDF and week6_delay_deepdive.py

- week7/ — 5 optimization recommendations PDF, 4 labeled charts, and week7_optimization_analysis.ipynb

- week7/ — 5 optimization recommendations PDF, 4 labeled charts, and week7_optimization_analysis.ipynb

- week8/ — CSV-feed GIS refresh plan PDF, GeoJSON export, stop-grid map, and week8_csv_feed_gis.ipynb

- week9/ — Dashboard v1 peer-review PDF, week9_csv_feed_reconciliation.sql, and week9_dashboard_v1_qa.py

- week11/ — Integration & criteria review PDF and verify_integration.py

- week12/ — Final 2-page strategic brief, cover note, deliverable index, and engagement reflection
