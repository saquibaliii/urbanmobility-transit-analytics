# UrbanMobility Transit Analytics

12-week transit analytics project analyzing ridership, delay, congestion, and graph-based route optimization across two metro cities.

## Repository Structure
- `week1/week1_urbanmobility_milestone_v2.pdf` — Stakeholder brief restatement, 5 analytical questions, 8-file data pack & tool inventory, imputation rules, and 12-week acceptance criteria mapping.
- `week1/audit_completeness.py` — Script computing row/column counts, duplicates, cell-level completeness %, and highest-null columns across local CSV files.

## Running the Completeness Audit
Place the provided project CSV files in a local `data/raw/` folder (ignored by Git) and run:

```bash
pip install pandas
python week1/audit_completeness.py
```
