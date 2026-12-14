"""Загрузка 12 xlsx, очистка, сохранение в parquet."""
import glob
import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_raw(raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    files = sorted(glob.glob(str(raw_dir / "*.xlsx")))
    if not files:
        raise FileNotFoundError(f"Нет xlsx в {raw_dir}")
    frames = []
    for f in files:
        df = pd.read_excel(f)
        df["source_file"] = Path(f).name
        frames.append(df)
    data = pd.concat(frames, ignore_index=True)
    data.columns = [c.strip().lower().replace(" ", "_") for c in data.columns]
    return data


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    report = {"raw_rows": len(df), "raw_users": int(df["user_id"].nunique())}

    df["start_time"] = pd.to_datetime(df["start_time"], errors="coerce")
    df["end_time"] = pd.to_datetime(df["end_time"], errors="coerce")
    bad_time = df["start_time"].isna() | df["end_time"].isna() | (df["end_time"] < df["start_time"])
    report["bad_time_rows"] = int(bad_time.sum())
    df = df.loc[~bad_time].copy()

    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    bad_coord = df["latitude"].isna() | df["longitude"].isna()
    report["missing_coord_rows"] = int(bad_coord.sum())
    report["missing_coord_pct"] = round(100 * bad_coord.mean(), 2)
    df = df.loc[~bad_coord].copy()

    before = len(df)
    df = df.drop_duplicates(subset=["user_id", "start_time", "end_time", "latitude", "longitude"])
    report["duplicates_removed"] = before - len(df)

    df["duration_sec"] = (df["end_time"] - df["start_time"]).dt.total_seconds()
    cap = df["duration_sec"].quantile(0.999)
    report["duration_cap_sec"] = float(cap)
    report["duration_outliers"] = int((df["duration_sec"] > cap).sum())
    df = df.loc[df["duration_sec"] <= cap].copy()

    df["tower_id"] = df["latitude"].round(4).astype(str) + "_" + df["longitude"].round(4).astype(str)
    df = df.sort_values(["user_id", "start_time"]).reset_index(drop=True)

    report.update({
        "clean_rows": len(df),
        "clean_users": int(df["user_id"].nunique()),
        "unique_towers": int(df["tower_id"].nunique()),
        "date_min": str(df["start_time"].min()),
        "date_max": str(df["end_time"].max()),
    })
    return df, report


if __name__ == "__main__":
    raw = load_raw()
    clean_df, rep = clean(raw)
    clean_df.to_parquet(OUT_DIR / "sessions.parquet", index=False)
    (OUT_DIR / "quality_report.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    print(clean_df.head())
