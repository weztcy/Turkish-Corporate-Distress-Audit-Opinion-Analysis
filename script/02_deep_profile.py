"""
Stage 3 (Deep): Investigate duplicate keys, score divergences, income/cashflow columns, and audit metadata
"""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
F1 = ROOT / "dataset" / "financial_data.csv"
F2 = ROOT / "dataset" / "financial_data_ratios_scores_and_audit_opinions.csv"


def main():
    df1 = pd.read_csv(F1, low_memory=False)
    df2 = pd.read_csv(F2, low_memory=False)

    # 1. Inspect df2 duplicates on (Sirket, Donem)
    dup2 = df2[df2.duplicated(subset=["Sirket", "Donem"], keep=False)].sort_values(["Sirket", "Donem", "submission_date"])
    print("=== DF2 DUPLICATE (Sirket, Donem) INSPECTION ===")
    print("Total rows in duplicate groups:", len(dup2), "Unique duplicate keys:", dup2.groupby(["Sirket", "Donem"]).ngroups)
    sample_keys = dup2[["Sirket", "Donem"]].drop_duplicates().head(5)
    for _, row in sample_keys.iterrows():
        sub = dup2[(dup2["Sirket"] == row["Sirket"]) & (dup2["Donem"] == row["Donem"])]
        cols_show = ["Sirket", "Donem", "TOPLAM VARLIKLAR", "Cari_Oran", "Altman_Z_Skoru", "notification_id", "submission_date", "audit_company", "audit_type", "opinion_type"]
        print(f"\nKey: {row['Sirket']} | {row['Donem']} (n={len(sub)})")
        print(sub[cols_show].to_string(index=False))

    # Check if duplicates in df2 have identical financial numbers or different financial numbers
    grp = dup2.groupby(["Sirket", "Donem"])
    n_diff_assets = (grp["TOPLAM VARLIKLAR"].nunique(dropna=False) > 1).sum()
    n_diff_notif = (grp["notification_id"].nunique(dropna=False) > 1).sum()
    n_diff_opinion = (grp["opinion_type"].nunique(dropna=False) > 1).sum()
    print(f"\nAmong {grp.ngroups} duplicate (Sirket, Donem) groups in df2:")
    print(f"  Groups with >1 distinct TOPLAM VARLIKLAR: {n_diff_assets}")
    print(f"  Groups with >1 distinct notification_id: {n_diff_notif}")
    print(f"  Groups with >1 distinct opinion_type: {n_diff_opinion}")

    # 2. Inspect df1 duplicates on (Şirketin Kodu, Yıl, Periyot)
    dup1 = df1[df1.duplicated(subset=["Şirketin Kodu", "Yıl", "Periyot"], keep=False)].sort_values(["Şirketin Kodu", "Yıl", "Periyot"])
    print("\n=== DF1 DUPLICATE (Şirketin Kodu, Yıl, Periyot) INSPECTION ===")
    print("Total rows in duplicate groups:", len(dup1), "Unique duplicate keys:", dup1.groupby(["Şirketin Kodu", "Yıl", "Periyot"]).ngroups)
    print(dup1[["Şirket Adı", "Şirketin Kodu", "Yıl", "Periyot", "Toplam Varlıklar", "Altman Z-Skoru", "Görüs Tipi"]].head(12).to_string(index=False))

    # 3. Inspect Altman Z difference between df1 and df2 on unique keys
    df2_parts = df2["Donem"].astype(str).str.split("/", expand=True)
    df2_meta = pd.DataFrame({
        "_yr": pd.to_numeric(df2_parts[0], errors="coerce"),
        "_per": pd.to_numeric(df2_parts[1], errors="coerce").map({3: "3 Aylık", 6: "6 Aylık", 9: "9 Aylık", 12: "Yıllık"}),
    })
    df2_aug = pd.concat([df2, df2_meta], axis=1)
    # pick unique keys in both for clean comparison
    d1_u = df1.drop_duplicates(subset=["Şirketin Kodu", "Yıl", "Periyot"], keep="first")
    d2_u = df2_aug.drop_duplicates(subset=["Sirket", "_yr", "_per"], keep="first")
    m = d1_u.merge(d2_u, left_on=["Şirketin Kodu", "Yıl", "Periyot"], right_on=["Sirket", "_yr", "_per"], how="inner")
    print("\n=== SCORE COMPARISON (Unique keys, n={}) ===".format(len(m)))
    for c1, c2 in [
        ("Toplam Varlıklar", "TOPLAM VARLIKLAR"),
        ("Cari Oran", "Cari_Oran"),
        ("Altman Z-Skoru", "Altman_Z_Skoru"),
        ("Springate Skoru", "Springate_Skoru"),
        ("Zmijewski Skoru", "Zmijewski_Skoru"),
    ]:
        s1 = pd.to_numeric(m[c1], errors="coerce")
        s2 = pd.to_numeric(m[c2], errors="coerce")
        valid = np.isfinite(s1) & np.isfinite(s2)
        diff = (s1[valid] - s2[valid]).abs()
        exact_match = (diff < 1e-6).sum()
        print(f"  {c1} vs {c2}: valid={valid.sum()}, exact(<1e-6)={exact_match} ({exact_match/valid.sum()*100:.1f}%), median_diff={diff.median():.6f}, p95_diff={diff.quantile(0.95):.4f}")

    # Inspect 5 rows where Altman Z differs
    diff_az = m[np.isfinite(m["Altman Z-Skoru"]) & np.isfinite(m["Altman_Z_Skoru"]) & ((m["Altman Z-Skoru"] - m["Altman_Z_Skoru"]).abs() > 0.01)]
    print("\nSample Altman Z differences:")
    print(diff_az[["Şirketin Kodu", "Yıl", "Periyot", "Toplam Varlıklar", "TOPLAM VARLIKLAR", "Altman Z-Skoru", "Altman_Z_Skoru", "L Model Skoru"]].head(5).to_string(index=False))

    # 4. Print income statement and cash flow column names in df2 (indices 50..149)
    print("\n=== DF2 COLUMNS 45..150 ===")
    for i in range(45, 150):
        print(f"  [{i:03d}] {df2.columns[i]!r} (non-null={df2.iloc[:, i].notna().sum()})")

    # 5. Year coverage comparison
    print("\n=== YEAR COVERAGE ===")
    print("df1 years:", df1["Yıl"].value_counts().sort_index().to_dict())
    print("df2 Donem years:", df2_aug["_yr"].value_counts().sort_index().to_dict())
    print("df2 audit opinion non-null by year:")
    print(df2_aug.groupby("_yr")["opinion_type"].apply(lambda s: s.notna().sum()).to_dict())
    print("df1 Görüs Tipi non-null by year:")
    print(df1.groupby("Yıl")["Görüs Tipi"].apply(lambda s: s.notna().sum()).to_dict())


if __name__ == "__main__":
    main()
