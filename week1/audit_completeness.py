from pathlib import Path
import pandas as pd

data_dir = Path("data/raw")
rows = []
for path in sorted(data_dir.glob("*.csv")):
    df = pd.read_csv(path)
    total_cells = df.shape[0] * df.shape[1]
    null_cells = int(df.isna().sum().sum())
    completeness_pct = round(100 * (1 - null_cells / total_cells), 2) if total_cells else 0.0
    worst_col = df.isna().mean().idxmax() if df.shape[1] else None
    worst_null_pct = round(100 * df[worst_col].isna().mean(), 2) if worst_col else 0.0
    rows.append({
        "file": path.name,
        "rows": len(df),
        "cols": df.shape[1],
        "duplicate_rows": int(df.duplicated().sum()),
        "completeness_pct": completeness_pct,
        "highest_null_col": f"{worst_col} ({worst_null_pct}%)" if worst_col else "none",
    })

if rows:
    print(pd.DataFrame(rows).to_string(index=False))
else:
    print(f"No CSV files found in {data_dir.resolve()}")
