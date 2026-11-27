"""
Stage 3 (Anomalies & Missingness): Inspect NaN financial rows, inf values, 66 multi-opinion groups,
and keys unique to df1 vs df2.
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

    # 1. NaN TOPLAM VARLIKLAR in df2
    nan_fin = df2[df2["TOPLAM VARLIKLAR"].isna()]
    print(f"df2 rows with NaN TOPLAM VARLIKLAR: {len(nan_fin)}")
    print("  of which have opinion_type non-null:", nan_fin["opinion_type"].notna().sum())
    print("  of which have Donem year distribution:", nan_fin["Donem"].str.split("/").str[0].value_counts().sort_index().to_dict())

    # 2. Zero TOPLAM VARLIKLAR in df2 (non-NaN)
    zero_fin = df2[df2["TOPLAM VARLIKLAR"] == 0]
    print(f"df2 rows with TOPLAM VARLIKLAR == 0: {len(zero_fin)}")
    print("  of which have opinion_type non-null:", zero_fin["opinion_type"].notna().sum())
    print("  of which have Satış Gelirleri == 0:", (zero_fin["Satış Gelirleri"] == 0).sum())

    # 3. 66 multi-opinion groups in df2
    dup2 = df2[df2.duplicated(subset=["Sirket", "Donem"], keep=False)].copy()
    grp = dup2.groupby(["Sirket", "Donem"])["opinion_type"].nunique(dropna=False)
    multi_op_keys = grp[grp > 1].index
    print(f"\nMulti-opinion (Sirket, Donem) groups in df2: {len(multi_op_keys)}")
    for k in list(multi_op_keys)[:6]:
        sub = dup2[(dup2["Sirket"] == k[0]) & (dup2["Donem"] == k[1])]
        print(sub[["Sirket", "Donem", "notification_id", "submission_date", "audit_company", "audit_type", "opinion_type"]].to_string(index=False))
        print("-" * 40)

    # 4. Exact keys only in df1 vs df2
    df2_parts = df2["Donem"].astype(str).str.split("/", expand=True)
    df2_yr = pd.to_numeric(df2_parts[0], errors="coerce")
    df2_per = pd.to_numeric(df2_parts[1], errors="coerce").map({3: "3 Aylık", 6: "6 Aylık", 9: "9 Aylık", 12: "Yıllık"})
    k1 = set(zip(df1["Şirketin Kodu"], df1["Yıl"], df1["Periyot"]))
    k2 = set(zip(df2["Sirket"], df2_yr, df2_per))
    only1 = k1 - k2
    only2 = k2 - k1
    print(f"\nKeys only in df1: {len(only1)}")
    print("  by year:", pd.Series([x[1] for x in only1]).value_counts().sort_index().to_dict())
    print(f"Keys only in df2: {len(only2)}")
    print("  by year:", pd.Series([x[1] for x in only2]).value_counts().sort_index().to_dict())

    # 5. Company name mapping coverage
    # df1 has Şirket Adı for every row; df2 has company_name only when audit metadata is present
    names_df1 = df1.groupby("Şirketin Kodu")["Şirket Adı"].agg(lambda s: s.dropna().iloc[-1] if len(s.dropna()) else None)
    names_df2 = df2.groupby("Sirket")["company_name"].agg(lambda s: s.dropna().iloc[-1] if len(s.dropna()) else None)
    all_tickers = sorted(set(df1["Şirketin Kodu"].unique()) | set(df2["Sirket"].unique()))
    no_name = [t for t in all_tickers if pd.isna(names_df1.get(t)) and pd.isna(names_df2.get(t))]
    print(f"\nTotal unique tickers across both files: {len(all_tickers)}, without any company name: {len(no_name)}")
    if no_name:
        print("  Tickers without name:", no_name[:20])


if __name__ == "__main__":
    main()
