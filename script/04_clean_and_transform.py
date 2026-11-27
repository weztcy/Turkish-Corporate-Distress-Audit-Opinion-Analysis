"""
Stages 4 & 5: Data Cleaning & Transformation Pipeline
Project: Turkish Corporate Distress & Audit Opinion Analysis
Outputs (in dataset/, separate from raw CSVs):
  - dim_company.csv
  - dim_period.csv
  - dim_auditor.csv
  - fact_financial_distress_audit.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "dataset"
F1 = DATASET_DIR / "financial_data.csv"
F2 = DATASET_DIR / "financial_data_ratios_scores_and_audit_opinions.csv"


def classify_auditor(name: str):
    if pd.isna(name) or str(name).strip() == "":
        return "Tidak Diketahui", "Tidak Diketahui"
    u = str(name).upper().strip()
    if u.startswith("DRT "):
        return "Deloitte (DRT)", "Big 4"
    if u.startswith("GÜNEY ") or u.startswith("GUNEY "):
        return "EY (Güney)", "Big 4"
    if u.startswith("BAŞARAN NAS") or u.startswith("BASARAN NAS") or u.startswith("PWC "):
        return "PwC (Başaran Nas / PwC)", "Big 4"
    if u.startswith("AKİS ") or u.startswith("AKIS ") or u.startswith("KPMG "):
        return "KPMG (Akis / KPMG)", "Big 4"
    return "Non-Big 4", "Non-Big 4"


def main():
    print("Loading raw datasets...")
    df1 = pd.read_csv(F1, low_memory=False)
    df2 = pd.read_csv(F2, low_memory=False)

    raw_df1_rows = len(df1)
    raw_df2_rows = len(df2)

    # --- 1. Parse Donem in df2 ---
    donem_parts = df2["Donem"].astype(str).str.split("/", expand=True)
    yr_s = pd.to_numeric(donem_parts[0], errors="coerce").astype("Int64")
    mo_s = pd.to_numeric(donem_parts[1], errors="coerce").astype("Int64")
    period_map = {3: "3 Aylık", 6: "6 Aylık", 9: "9 Aylık", 12: "Yıllık"}
    qnum_map = {3: 1, 6: 2, 9: 3, 12: 4}
    per_s = mo_s.map(period_map)
    qnum_s = mo_s.map(qnum_map)
    pdate_s = pd.to_datetime(
        yr_s.astype(str) + "-" + mo_s.astype(str).str.zfill(2) + "-01",
        errors="coerce",
    ) + pd.offsets.MonthEnd(0)

    sub_date_parsed = pd.to_datetime(df2["submission_date"], format="%d.%m.%Y", errors="coerce")
    has_opinion = df2["opinion_type"].notna().astype(int)

    df2_meta = pd.DataFrame({
        "Company_Code": df2["Sirket"].astype(str).str.strip().str.upper(),
        "Donem_Clean": df2["Donem"].astype(str).str.strip(),
        "Year": yr_s,
        "Quarter_Num": qnum_s,
        "Period_Label": per_s,
        "Period_Date": pdate_s,
        "Submission_Date_Parsed": sub_date_parsed,
        "_has_opinion": has_opinion,
        "_notif_num": pd.to_numeric(df2["notification_id"], errors="coerce").fillna(-1),
    })
    df2_work = pd.concat([df2, df2_meta], axis=1)

    # --- 2. Deduplicate df2 at grain (Company_Code, Donem_Clean) ---
    # Sort so latest submission_date, highest notification_id, and non-null opinion come first
    df2_work = df2_work.sort_values(
        by=["Company_Code", "Donem_Clean", "_has_opinion", "Submission_Date_Parsed", "_notif_num"],
        ascending=[True, True, False, False, False],
        na_position="last",
    )
    multi_op_groups = (
        df2_work.groupby(["Company_Code", "Donem_Clean"])["opinion_type"].nunique(dropna=True) > 1
    ).sum()
    df2_dedup = df2_work.drop_duplicates(subset=["Company_Code", "Donem_Clean"], keep="first").copy()
    print(f"df2 deduplication: {raw_df2_rows} -> {len(df2_dedup)} unique (Company_Code, Donem) rows (multi-opinion conflict keys resolved to latest filing: {multi_op_groups})")

    # --- 3. Replace +/-inf with NaN in all numeric columns ---
    num_cols = df2_dedup.select_dtypes(include=[np.number]).columns
    inf_total = int(np.isinf(df2_dedup[num_cols]).sum().sum())
    df2_dedup[num_cols] = df2_dedup[num_cols].replace([np.inf, -np.inf], np.nan)
    print(f"Replaced {inf_total} +/-inf cells in deduplicated df2 with NaN")

    # --- 4. Filter out unpopulated / zero-asset rows ---
    n_nan_assets = int(df2_dedup["TOPLAM VARLIKLAR"].isna().sum())
    n_zero_neg_assets = int((df2_dedup["TOPLAM VARLIKLAR"].fillna(-1) <= 0).sum() - n_nan_assets)
    df2_valid = df2_dedup[df2_dedup["TOPLAM VARLIKLAR"] > 0].copy()
    print(f"Filtered unpopulated/zero-asset rows: dropped {n_nan_assets} NaN-asset + {n_zero_neg_assets} <=0-asset rows -> {len(df2_valid)} valid financial rows")

    # --- 5. Clean df1 and extract L Model Skoru, Company Name, and fallback Görüs Tipi ---
    df1_clean = df1.copy()
    df1_clean["Company_Code"] = df1_clean["Şirketin Kodu"].astype(str).str.strip().str.upper()
    df1_clean["Year"] = pd.to_numeric(df1_clean["Yıl"], errors="coerce").astype("Int64")
    df1_clean["Period_Label"] = df1_clean["Periyot"].astype(str).str.strip()
    df1_clean["Görüs Tipi"] = df1_clean["Görüs Tipi"].replace({
        "Görüş bildirmekten kaçınma": "Görüş Bildirmekten Kaçınma"
    })
    # Prefer rows with non-null Görüs Tipi and non-zero Toplam Varlıklar
    df1_clean["_has_op"] = df1_clean["Görüs Tipi"].notna().astype(int)
    df1_clean = df1_clean.sort_values(
        by=["Company_Code", "Year", "Period_Label", "Toplam Varlıklar", "_has_op"],
        ascending=[True, True, True, False, False],
    )
    df1_dedup = df1_clean.drop_duplicates(subset=["Company_Code", "Year", "Period_Label"], keep="first").copy()
    print(f"df1 deduplication: {raw_df1_rows} -> {len(df1_dedup)} unique (Company_Code, Year, Period_Label) rows")

    # Company name lookup from both sources
    names_1 = (
        df1_dedup.dropna(subset=["Şirket Adı"])
        .groupby("Company_Code")["Şirket Adı"]
        .last()
    )
    names_2 = (
        df2_valid.dropna(subset=["company_name"])
        .groupby("Company_Code")["company_name"]
        .last()
    )

    # Merge L Model Skoru and fallback Görüs Tipi onto df2_valid
    df1_enrich = df1_dedup[df1_dedup["Toplam Varlıklar"] > 0][
        ["Company_Code", "Year", "Period_Label", "L Model Skoru", "Görüs Tipi"]
    ].rename(columns={"L Model Skoru": "L_Model_Skoru", "Görüs Tipi": "Opinion_df1"})

    fact = df2_valid.merge(df1_enrich, on=["Company_Code", "Year", "Period_Label"], how="left")

    # Standardize opinion_type and check fallback from df1
    fact["Opinion_Raw"] = fact["opinion_type"].replace({
        "Görüş bildirmekten kaçınma": "Görüş Bildirmekten Kaçınma"
    })
    fallback_mask = fact["Opinion_Raw"].isna() & fact["Opinion_df1"].notna()
    print(f"Audit opinion fallback from df1 (where df2 opinion missing & df1 present): {int(fallback_mask.sum())} rows")
    fact.loc[fallback_mask, "Opinion_Raw"] = fact.loc[fallback_mask, "Opinion_df1"]

    # Clean L_Model_Skoru: in df1, 0.0 when missing/uncomputed? Check exact 0s
    l_zeros = int((fact["L_Model_Skoru"] == 0).sum())
    print(f"L_Model_Skoru exact 0.0 rows in matched valid records: {l_zeros}")

    # Company Name fill
    fact["Company_Name"] = fact["company_name"]
    mask_cname = fact["Company_Name"].isna()
    fact.loc[mask_cname, "Company_Name"] = fact.loc[mask_cname, "Company_Code"].map(names_1)
    mask_cname2 = fact["Company_Name"].isna()
    fact.loc[mask_cname2, "Company_Name"] = fact.loc[mask_cname2, "Company_Code"].map(names_2)
    fact["Company_Name"] = fact["Company_Name"].fillna(fact["Company_Code"])

    # --- 6. Feature Engineering (Stage 5) ---
    fact["Total_Assets"] = fact["TOPLAM VARLIKLAR"]
    fact["Current_Assets"] = fact["Dönen Varlıklar"]
    fact["Non_Current_Assets"] = fact["Duran Varlıklar"]
    fact["Cash_Equivalents"] = fact["  Nakit ve Nakit Benzerleri"]
    fact["Short_Term_Liabilities"] = fact["Kısa Vadeli Yükümlülükler"]
    fact["Long_Term_Liabilities"] = fact["Uzun Vadeli Yükümlülükler"]
    fact["Total_Liabilities"] = fact["Kısa Vadeli Yükümlülükler"].fillna(0) + fact["Uzun Vadeli Yükümlülükler"].fillna(0)
    fact["Total_Equity"] = fact["Özkaynaklar"]
    fact["Revenue"] = fact["Satış Gelirleri"]
    fact["Gross_Profit"] = fact["BRÜT KAR (ZARAR)"]
    fact["Operating_Profit"] = fact["FAALİYET KARI (ZARARI)"]
    fact["Net_Income"] = fact["DÖNEM KARI (ZARARI)"]
    fact["Free_Cash_Flow"] = fact["Serbest Nakit Akım"]
    fact["Working_Capital"] = fact["Current_Assets"] - fact["Short_Term_Liabilities"]

    fact["Total_Debt_Ratio"] = np.where(fact["Total_Assets"] > 0, fact["Total_Liabilities"] / fact["Total_Assets"], np.nan)
    fact["Equity_Ratio"] = np.where(fact["Total_Assets"] > 0, fact["Total_Equity"] / fact["Total_Assets"], np.nan)
    fact["Negative_Equity_Flag"] = (fact["Total_Equity"] < 0).astype(int)
    fact["Net_Loss_Flag"] = (fact["Net_Income"] < 0).astype(int)

    # Ratios & Distress Scores
    fact["Current_Ratio"] = fact["Cari_Oran"]
    fact["Quick_Ratio"] = fact["Asit_Test_Orani"]
    fact["ROA_Pct"] = fact["Aktif_Karlilik"]
    fact["ROE_Pct"] = fact["Ozsermaye_Karliligi"]
    fact["EBITDA_Margin_Pct"] = fact["FAVOK_Marji"]
    fact["Net_Margin_Pct"] = fact["Net_Kar_Marji"]
    fact["Debt_to_Equity"] = fact["Toplam_Borc_Ozsermaye"]
    fact["Financial_Leverage"] = fact["Finansal_Kaldirac"]
    fact["Net_Debt_to_EBITDA"] = fact["Net_Borc_FAVOK"]

    fact["Altman_Z_Score"] = fact["Altman_Z_Skoru"]
    fact["Springate_Score"] = fact["Springate_Skoru"]
    fact["Zmijewski_Score"] = fact["Zmijewski_Skoru"]

    # Distress Zone Classifications
    fact["Altman_Z_Zone"] = np.select(
        [
            fact["Altman_Z_Score"].isna(),
            fact["Altman_Z_Score"] < 1.81,
            fact["Altman_Z_Score"] < 2.99,
            fact["Altman_Z_Score"] >= 2.99,
        ],
        ["Tidak Tersedia", "Distress (<1.81)", "Grey Zone (1.81-2.99)", "Safe (>=2.99)"],
        default="Tidak Tersedia",
    )
    fact["Springate_Zone"] = np.select(
        [
            fact["Springate_Score"].isna(),
            fact["Springate_Score"] < 0.862,
            fact["Springate_Score"] >= 0.862,
        ],
        ["Tidak Tersedia", "Distress (<0.862)", "Safe (>=0.862)"],
        default="Tidak Tersedia",
    )
    fact["Zmijewski_Zone"] = np.select(
        [
            fact["Zmijewski_Score"].isna(),
            fact["Zmijewski_Score"] > 0.0,
            fact["Zmijewski_Score"] <= 0.0,
        ],
        ["Tidak Tersedia", "Distress (>0)", "Safe (<=0)"],
        default="Tidak Tersedia",
    )

    sig_altman = (fact["Altman_Z_Score"] < 1.81).fillna(False).astype(int)
    sig_spring = (fact["Springate_Score"] < 0.862).fillna(False).astype(int)
    sig_zmij = (fact["Zmijewski_Score"] > 0.0).fillna(False).astype(int)
    has_all_3 = fact["Altman_Z_Score"].notna() & fact["Springate_Score"].notna() & fact["Zmijewski_Score"].notna()

    fact["Distress_Signal_Count"] = np.where(has_all_3, sig_altman + sig_spring + sig_zmij, np.nan)
    fact["Composite_Risk_Tier"] = np.select(
        [
            ~has_all_3,
            fact["Distress_Signal_Count"] == 3,
            fact["Distress_Signal_Count"] == 2,
            fact["Distress_Signal_Count"] == 1,
            fact["Distress_Signal_Count"] == 0,
        ],
        [
            "Tidak Lengkap",
            "Risiko Tinggi (3/3)",
            "Risiko Menengah-Tinggi (2/3)",
            "Waspada (1/3)",
            "Sehat (0/3)",
        ],
        default="Tidak Lengkap",
    )
    fact["Is_High_Distress"] = np.where(has_all_3, (fact["Distress_Signal_Count"] >= 2).astype(int), np.nan)

    # Audit Opinion & Auditor Standardization
    fact["Audit_Opinion"] = fact["Opinion_Raw"].fillna("Tidak Diaudit / Kosong")
    fact["Opinion_Group"] = np.select(
        [
            fact["Opinion_Raw"].isna(),
            fact["Opinion_Raw"] == "Olumlu",
            fact["Opinion_Raw"].isin(["Şartlı", "Olumsuz", "Görüş Bildirmekten Kaçınma"]),
        ],
        ["Tanpa Opini", "Olumlu", "Non-Olumlu"],
        default="Tanpa Opini",
    )
    fact["Is_Audited"] = fact["Opinion_Raw"].notna().astype(int)
    fact["Is_Non_Olumlu"] = fact["Opinion_Raw"].isin(["Şartlı", "Olumsuz", "Görüş Bildirmekten Kaçınma"]).astype(int)

    fact["Audit_Company_Raw"] = fact["audit_company"].fillna("Tidak Diketahui")
    aud_classified = fact["Audit_Company_Raw"].apply(classify_auditor)
    fact["Auditor_Group"] = [x[0] for x in aud_classified]
    fact["Auditor_Tier"] = [x[1] for x in aud_classified]
    fact["Audit_Type"] = fact["audit_type"].fillna("Tidak Diketahui")

    # Reporting lag in days (only valid where submission >= period_date and reasonable <= 730 days or log all >=0)
    lag = (fact["Submission_Date_Parsed"] - fact["Period_Date"]).dt.days
    fact["Reporting_Lag_Days"] = np.where((lag >= 0) & (lag <= 1500), lag, np.nan)

    # Keys for Star Schema
    fact["Period_Key"] = fact["Year"].astype(str) + "Q" + fact["Quarter_Num"].astype(str)
    fact["Auditor_Key"] = fact["Audit_Company_Raw"]

    # --- 7. Build Star Schema Tables ---
    dim_company = (
        fact.groupby("Company_Code", as_index=False)
        .agg(
            Company_Name=("Company_Name", "last"),
            First_Year=("Year", "min"),
            Last_Year=("Year", "max"),
            Total_Periods=("Period_Key", "count"),
            Ever_Non_Olumlu=("Is_Non_Olumlu", "max"),
            Ever_High_Distress=("Is_High_Distress", "max"),
        )
        .sort_values("Company_Code")
    )

    dim_period = (
        fact[["Period_Key", "Donem", "Year", "Quarter_Num", "Period_Label", "Period_Date"]]
        .drop_duplicates(subset=["Period_Key"])
        .sort_values(["Year", "Quarter_Num"])
        .copy()
    )
    dim_period["Is_Annual"] = (dim_period["Quarter_Num"] == 4).astype(int)
    dim_period["Is_Audit_Mandatory_Period"] = dim_period["Quarter_Num"].isin([2, 4]).astype(int)
    dim_period["Period_Date"] = dim_period["Period_Date"].dt.strftime("%Y-%m-%d")

    dim_auditor = (
        fact[["Auditor_Key", "Audit_Company_Raw", "Auditor_Group", "Auditor_Tier"]]
        .drop_duplicates(subset=["Auditor_Key"])
        .sort_values(["Auditor_Tier", "Auditor_Group", "Auditor_Key"])
    )

    fact_cols = [
        "Company_Code",
        "Period_Key",
        "Auditor_Key",
        "Donem",
        "Year",
        "Quarter_Num",
        "Period_Label",
        "Period_Date",
        "Total_Assets",
        "Current_Assets",
        "Non_Current_Assets",
        "Cash_Equivalents",
        "Short_Term_Liabilities",
        "Long_Term_Liabilities",
        "Total_Liabilities",
        "Total_Equity",
        "Working_Capital",
        "Revenue",
        "Gross_Profit",
        "Operating_Profit",
        "Net_Income",
        "Free_Cash_Flow",
        "Total_Debt_Ratio",
        "Equity_Ratio",
        "Negative_Equity_Flag",
        "Net_Loss_Flag",
        "Current_Ratio",
        "Quick_Ratio",
        "ROA_Pct",
        "ROE_Pct",
        "EBITDA_Margin_Pct",
        "Net_Margin_Pct",
        "Debt_to_Equity",
        "Financial_Leverage",
        "Net_Debt_to_EBITDA",
        "Altman_Z_Score",
        "Springate_Score",
        "Zmijewski_Score",
        "L_Model_Skoru",
        "Altman_Z_Zone",
        "Springate_Zone",
        "Zmijewski_Zone",
        "Distress_Signal_Count",
        "Composite_Risk_Tier",
        "Is_High_Distress",
        "Audit_Opinion",
        "Opinion_Group",
        "Is_Audited",
        "Is_Non_Olumlu",
        "Audit_Type",
        "Auditor_Group",
        "Auditor_Tier",
        "Reporting_Lag_Days",
    ]
    fact_out = fact[fact_cols].copy()
    fact_out["Period_Date"] = fact_out["Period_Date"].dt.strftime("%Y-%m-%d")

    # Round float columns cleanly? No—preserve full precision in CSV so DAX/Python reconcile exactly!

    # Validation checks
    assert fact_out.duplicated(subset=["Company_Code", "Period_Key"]).sum() == 0, "Duplicate keys in fact!"
    assert dim_company["Company_Code"].is_unique, "dim_company key not unique!"
    assert dim_period["Period_Key"].is_unique, "dim_period key not unique!"
    assert dim_auditor["Auditor_Key"].is_unique, "dim_auditor key not unique!"

    # Save Star Schema CSVs
    dim_company.to_csv(DATASET_DIR / "dim_company.csv", index=False, encoding="utf-8-sig")
    dim_period.to_csv(DATASET_DIR / "dim_period.csv", index=False, encoding="utf-8-sig")
    dim_auditor.to_csv(DATASET_DIR / "dim_auditor.csv", index=False, encoding="utf-8-sig")
    fact_out.to_csv(DATASET_DIR / "fact_financial_distress_audit.csv", index=False, encoding="utf-8-sig")

    print("\n=== TRANSFORMATION VALIDATION SUMMARY ===")
    print(f"dim_company: {len(dim_company)} rows")
    print(f"dim_period:  {len(dim_period)} rows ({dim_period['Period_Date'].min()} to {dim_period['Period_Date'].max()})")
    print(f"dim_auditor: {len(dim_auditor)} rows")
    print(f"fact_financial_distress_audit: {len(fact_out)} rows x {len(fact_out.columns)} cols")
    print("Audited rows:", int(fact_out["Is_Audited"].sum()), "| Non-Olumlu rows:", int(fact_out["Is_Non_Olumlu"].sum()))
    print("Opinion breakdown:\n", fact_out["Audit_Opinion"].value_counts())
    print("Composite Risk Tier breakdown:\n", fact_out["Composite_Risk_Tier"].value_counts())

    # Balance sheet identity check
    bs_diff = (fact_valid := df2_valid)["TOPLAM VARLIKLAR"] - fact_valid["TOPLAM KAYNAKLAR"]
    print(f"Balance sheet identity (Assets == Liabilities+Equity) exact (<1 TRY): {(bs_diff.abs() < 1).sum()} / {len(bs_diff)}")


if __name__ == "__main__":
    main()
