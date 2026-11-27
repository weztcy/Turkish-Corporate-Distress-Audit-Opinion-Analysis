"""
Stage 2 & 3: Comprehensive Schema Inspection and Data Quality Profiling
Project: Turkish Corporate Distress & Audit Opinion Analysis
"""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "dataset"

F1 = DATASET_DIR / "financial_data.csv"
F2 = DATASET_DIR / "financial_data_ratios_scores_and_audit_opinions.csv"


def main():
    df1 = pd.read_csv(F1, low_memory=False)
    df2 = pd.read_csv(F2, low_memory=False)

    print("=== DATASET 1: financial_data.csv ===")
    print(f"Shape: {df1.shape[0]} rows x {df1.shape[1]} cols")
    print("Columns:", list(df1.columns))

    print("\n=== DATASET 2: financial_data_ratios_scores_and_audit_opinions.csv ===")
    print(f"Shape: {df2.shape[0]} rows x {df2.shape[1]} cols")
    print("Columns (with index):")
    for i, c in enumerate(df2.columns):
        print(f"  [{i:03d}] {c!r} ({df2[c].dtype}, non-null={df2[c].notna().sum()})")

    # Check period mapping in df2
    df2_donem_parts = df2["Donem"].astype(str).str.split("/", expand=True)
    df2["_donem_year"] = pd.to_numeric(df2_donem_parts[0], errors="coerce")
    df2["_donem_month"] = pd.to_numeric(df2_donem_parts[1], errors="coerce")
    period_map = {3: "3 Aylık", 6: "6 Aylık", 9: "9 Aylık", 12: "Yıllık"}
    df2["_donem_period"] = df2["_donem_month"].map(period_map)

    print("\n=== OVERLAP & GRAIN CHECK ===")
    print("df1 exact duplicates:", df1.duplicated().sum())
    print("df1 key (Şirketin Kodu, Yıl, Periyot) duplicates:", df1.duplicated(subset=["Şirketin Kodu", "Yıl", "Periyot"]).sum())
    print("df2 exact duplicates:", df2.duplicated().sum())
    print("df2 key (Sirket, Donem) duplicates:", df2.duplicated(subset=["Sirket", "Donem"]).sum())

    k1 = set(zip(df1["Şirketin Kodu"].astype(str), df1["Yıl"].astype(int), df1["Periyot"].astype(str)))
    k2 = set(zip(df2["Sirket"].astype(str), df2["_donem_year"].fillna(-1).astype(int), df2["_donem_period"].astype(str)))
    print(f"Unique keys in df1: {len(k1)}")
    print(f"Unique keys in df2: {len(k2)}")
    print(f"Intersection (k1 & k2): {len(k1 & k2)}")
    print(f"Only in df1 (k1 - k2): {len(k1 - k2)}")
    print(f"Only in df2 (k2 - k1): {len(k2 - k1)}")

    # Check if df2 year/period matches _donem_year/_donem_period where non-null
    sub_audit = df2[df2["year"].notna()].copy()
    yr_mismatch = (sub_audit["year"].astype(int) != sub_audit["_donem_year"].astype(int)).sum()
    per_mismatch = (sub_audit["period"].astype(str) != sub_audit["_donem_period"].astype(str)).sum()
    print(f"df2 audit year vs Donem year mismatches: {yr_mismatch} / {len(sub_audit)}")
    print(f"df2 audit period vs Donem period mismatches: {per_mismatch} / {len(sub_audit)}")

    # Check overlapping columns between df1 and df2
    print("\n=== OVERLAP SAMPLE CHECK (Altman Z-Skoru, Cari Oran, Opinion) ===")
    m = df1.merge(
        df2,
        left_on=["Şirketin Kodu", "Yıl", "Periyot"],
        right_on=["Sirket", "_donem_year", "_donem_period"],
        how="inner",
        suffixes=("_df1", "_df2"),
    )
    print("Merged inner rows:", len(m))
    if "Altman_Z_Skoru" in df2.columns:
        az_diff = (pd.to_numeric(m["Altman Z-Skoru"], errors="coerce") - pd.to_numeric(m["Altman_Z_Skoru"], errors="coerce")).abs()
        print("Altman Z max abs diff (non-null both):", az_diff.max(), "median diff:", az_diff.median())
    if "Cari Oran" in df1.columns and "Cari_Oran" in df2.columns:
        co_diff = (pd.to_numeric(m["Cari Oran"], errors="coerce") - pd.to_numeric(m["Cari_Oran"], errors="coerce")).abs()
        print("Cari Oran max abs diff:", co_diff.max(), "median diff:", co_diff.median())

    # Check opinion comparison
    op_comp = m[["Görüs Tipi", "opinion_type"]].fillna("MISSING")
    print("Opinion cross-tab (df1 Görüs Tipi vs df2 opinion_type):")
    print(pd.crosstab(op_comp["Görüs Tipi"], op_comp["opinion_type"]))

    # Check inf/-inf across df1 and df2 numeric columns
    print("\n=== INFINITE / ZERO-PLACEHOLDER / NEGATIVE CHECKS ===")
    for name, d in [("df1", df1), ("df2", df2)]:
        num_cols = d.select_dtypes(include=[np.number]).columns
        inf_counts = {c: int(np.isinf(d[c]).sum()) for c in num_cols if np.isinf(d[c]).sum() > 0}
        print(f"{name} columns with +/-inf ({len(inf_counts)}):", inf_counts)

    # Check all-zero financial rows in df1 and df2
    df1_zero_assets = (pd.to_numeric(df1["Toplam Varlıklar"], errors="coerce").fillna(0) == 0).sum()
    df2_zero_assets = (pd.to_numeric(df2["TOPLAM VARLIKLAR"], errors="coerce").fillna(0) == 0).sum()
    print(f"df1 rows with Toplam Varlıklar == 0: {df1_zero_assets} ({df1_zero_assets/len(df1)*100:.2f}%)")
    print(f"df2 rows with TOPLAM VARLIKLAR == 0: {df2_zero_assets} ({df2_zero_assets/len(df2)*100:.2f}%)")


if __name__ == "__main__":
    main()
