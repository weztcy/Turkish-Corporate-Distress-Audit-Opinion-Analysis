"""
Stages 6 & 7: Exploratory Data Analysis & Statistical Distress-Audit Analysis
Project: Turkish Corporate Distress & Audit Opinion Analysis
Computes verified descriptive stats, trends, segmentations, correlations, and hypothesis tests.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "dataset"
FACT_PATH = DATASET_DIR / "fact_financial_distress_audit.csv"
DIM_COMP_PATH = DATASET_DIR / "dim_company.csv"
RAW_F2 = DATASET_DIR / "financial_data_ratios_scores_and_audit_opinions.csv"


def main():
    fact = pd.read_csv(FACT_PATH, low_memory=False)
    dim_comp = pd.read_csv(DIM_COMP_PATH, low_memory=False)
    fact = fact.merge(dim_comp[["Company_Code", "Company_Name"]], on="Company_Code", how="left")
    print(f"Loaded fact_financial_distress_audit: {fact.shape}")

    # Check 2025/12 in raw df2
    raw2 = pd.read_csv(RAW_F2, usecols=["Sirket", "Donem", "TOPLAM VARLIKLAR"], low_memory=False)
    r2025_12 = raw2[raw2["Donem"] == "2025/12"]
    print(f"Raw 2025/12 rows: {len(r2025_12)}, non-null TOPLAM VARLIKLAR: {r2025_12['TOPLAM VARLIKLAR'].notna().sum()}, >0: {(r2025_12['TOPLAM VARLIKLAR'] > 0).sum()}")

    # 1. Univariate descriptive stats (raw + winsorized reference)
    key_vars = [
        "Total_Assets", "Total_Equity", "Revenue", "Net_Income",
        "Current_Ratio", "ROA_Pct", "ROE_Pct", "EBITDA_Margin_Pct", "Net_Margin_Pct",
        "Total_Debt_Ratio", "Financial_Leverage", "Altman_Z_Score",
        "Springate_Score", "Zmijewski_Score", "L_Model_Skoru", "Reporting_Lag_Days"
    ]
    print("\n=== UNIVARIATE DESCRIPTIVE STATS ===")
    stats_rows = []
    for col in key_vars:
        s = fact[col].dropna()
        stats_rows.append({
            "Variable": col,
            "Count": len(s),
            "Missing": int(fact[col].isna().sum()),
            "Mean": s.mean(),
            "Std": s.std(),
            "P05": s.quantile(0.05),
            "P25": s.quantile(0.25),
            "Median": s.median(),
            "P75": s.quantile(0.75),
            "P95": s.quantile(0.95),
            "Min": s.min(),
            "Max": s.max(),
        })
    stats_df = pd.DataFrame(stats_rows)
    print(stats_df.to_string(index=False))

    # 2. Annual Trend (2008-2025)
    print("\n=== ANNUAL TREND (2008-2025) ===")
    ann = fact.groupby("Year").agg(
        Total_Filings=("Company_Code", "count"),
        Unique_Companies=("Company_Code", "nunique"),
        Audited_Filings=("Is_Audited", "sum"),
        Non_Olumlu_Count=("Is_Non_Olumlu", "sum"),
        High_Distress_Count=("Is_High_Distress", "sum"),
        Median_Altman_Z=("Altman_Z_Score", "median"),
        Median_Springate=("Springate_Score", "median"),
        Median_Zmijewski=("Zmijewski_Score", "median"),
        Median_Current_Ratio=("Current_Ratio", "median"),
        Median_ROA=("ROA_Pct", "median"),
        Neg_Equity_Count=("Negative_Equity_Flag", "sum"),
    ).reset_index()
    ann["Non_Olumlu_Rate_Pct"] = np.where(ann["Audited_Filings"] > 0, ann["Non_Olumlu_Count"] / ann["Audited_Filings"] * 100, np.nan)
    ann["High_Distress_Rate_Pct"] = ann["High_Distress_Count"] / ann["Total_Filings"] * 100
    print(ann.round(3).to_string(index=False))

    # 3. Audited subset: Distress vs Audit Opinion (Core Business Question!)
    aud = fact[fact["Is_Audited"] == 1].copy()
    print(f"\n=== AUDITED SUBSET ANALYSIS (n={len(aud)}) ===")
    op_summary = aud.groupby("Audit_Opinion").agg(
        Count=("Company_Code", "count"),
        Share_Pct=("Company_Code", lambda s: len(s) / len(aud) * 100),
        Median_Altman_Z=("Altman_Z_Score", "median"),
        Median_Springate=("Springate_Score", "median"),
        Median_Zmijewski=("Zmijewski_Score", "median"),
        Median_L_Model=("L_Model_Skoru", "median"),
        Median_Current_Ratio=("Current_Ratio", "median"),
        Median_ROA=("ROA_Pct", "median"),
        Median_Debt_Ratio=("Total_Debt_Ratio", "median"),
        High_Distress_Rate_Pct=("Is_High_Distress", lambda s: s.mean() * 100),
        Neg_Equity_Rate_Pct=("Negative_Equity_Flag", lambda s: s.mean() * 100),
        Net_Loss_Rate_Pct=("Net_Loss_Flag", lambda s: s.mean() * 100),
        Median_Lag_Days=("Reporting_Lag_Days", "median"),
    ).reset_index()
    print(op_summary.round(3).to_string(index=False))

    # 4. Non-Olumlu Rate by Composite Risk Tier (in Audited subset)
    print("\n=== NON-OLUMLU RATE BY COMPOSITE RISK TIER ===")
    tier_tbl = aud.groupby("Composite_Risk_Tier").agg(
        Audited_Filings=("Company_Code", "count"),
        Non_Olumlu_Count=("Is_Non_Olumlu", "sum"),
        Disclaimer_Adverse=("Audit_Opinion", lambda s: s.isin(["Görüş Bildirmekten Kaçınma", "Olumsuz"]).sum()),
        Median_Altman_Z=("Altman_Z_Score", "median"),
        Median_ROA=("ROA_Pct", "median"),
        Median_Lag_Days=("Reporting_Lag_Days", "median"),
    ).reset_index()
    tier_tbl["Non_Olumlu_Rate_Pct"] = tier_tbl["Non_Olumlu_Count"] / tier_tbl["Audited_Filings"] * 100
    print(tier_tbl.round(3).to_string(index=False))

    # 5. Auditor Tier & Top Audit Firms Analysis
    print("\n=== AUDITOR TIER ANALYSIS ===")
    aud_tier = aud.groupby("Auditor_Tier").agg(
        Audited_Filings=("Company_Code", "count"),
        Unique_Companies=("Company_Code", "nunique"),
        Non_Olumlu_Count=("Is_Non_Olumlu", "sum"),
        High_Distress_Rate_Pct=("Is_High_Distress", lambda s: s.mean() * 100),
        Median_Altman_Z=("Altman_Z_Score", "median"),
        Median_Assets_TRY_M=("Total_Assets", lambda s: s.median() / 1e6),
        Median_Lag_Days=("Reporting_Lag_Days", "median"),
    ).reset_index()
    aud_tier["Non_Olumlu_Rate_Pct"] = aud_tier["Non_Olumlu_Count"] / aud_tier["Audited_Filings"] * 100
    print(aud_tier.round(3).to_string(index=False))

    print("\n=== AUDITOR GROUP BREAKDOWN ===")
    aud_grp = aud.groupby("Auditor_Group").agg(
        Audited_Filings=("Company_Code", "count"),
        Non_Olumlu_Count=("Is_Non_Olumlu", "sum"),
        High_Distress_Rate_Pct=("Is_High_Distress", lambda s: s.mean() * 100),
        Median_Assets_TRY_M=("Total_Assets", lambda s: s.median() / 1e6),
    ).reset_index()
    aud_grp["Non_Olumlu_Rate_Pct"] = aud_grp["Non_Olumlu_Count"] / aud_grp["Audited_Filings"] * 100
    print(aud_grp.round(3).to_string(index=False))

    # 6. Audit Type (Sürekli vs Sınırlı vs Özel)
    print("\n=== AUDIT TYPE BREAKDOWN ===")
    atype = aud.groupby("Audit_Type").agg(
        Audited_Filings=("Company_Code", "count"),
        Non_Olumlu_Count=("Is_Non_Olumlu", "sum"),
        High_Distress_Rate_Pct=("Is_High_Distress", lambda s: s.mean() * 100),
        Median_Lag_Days=("Reporting_Lag_Days", "median"),
    ).reset_index()
    atype["Non_Olumlu_Rate_Pct"] = atype["Non_Olumlu_Count"] / atype["Audited_Filings"] * 100
    print(atype.round(3).to_string(index=False))

    # 7. Statistical Hypothesis Tests (Audited Subset)
    print("\n=== STATISTICAL HYPOTHESIS TESTS ===")
    g_clean = aud[aud["Opinion_Group"] == "Olumlu"]
    g_mod = aud[aud["Opinion_Group"] == "Non-Olumlu"]

    for col in ["Altman_Z_Score", "Springate_Score", "Zmijewski_Score", "L_Model_Skoru", "Current_Ratio", "ROA_Pct", "Total_Debt_Ratio", "Reporting_Lag_Days"]:
        s1 = g_clean[col].dropna()
        s2 = g_mod[col].dropna()
        u_stat, p_val = stats.mannwhitneyu(s1, s2, alternative="two-sided")
        # Rank-biserial correlation effect size r = 1 - 2U/(n1*n2)
        n1, n2 = len(s1), len(s2)
        rbc = 1 - (2 * u_stat) / (n1 * n2)
        print(f"  Mann-Whitney U ({col}): Olumlu med={s1.median():.4f} (n={n1}) vs Non-Olumlu med={s2.median():.4f} (n={n2}) | U={u_stat:.0f}, p={p_val:.3e}, rank_biserial={rbc:.4f}")

    # Chi-Square: Composite Risk Tier vs Non-Olumlu
    aud_complete = aud[aud["Composite_Risk_Tier"] != "Tidak Lengkap"]
    ct_risk = pd.crosstab(aud_complete["Composite_Risk_Tier"], aud_complete["Opinion_Group"])
    chi2, p_chi, dof, _ = stats.chi2_contingency(ct_risk)
    n_tot = ct_risk.values.sum()
    cramers_v = np.sqrt(chi2 / (n_tot * (min(ct_risk.shape) - 1)))
    print(f"  Chi-Square (Composite_Risk_Tier vs Opinion_Group): chi2={chi2:.2f}, dof={dof}, p={p_chi:.3e}, Cramer's V={cramers_v:.4f}")

    # Chi-Square: Auditor Tier (Big 4 vs Non-Big 4) vs Opinion_Group (exclude Tidak Diketahui)
    aud_known_tier = aud[aud["Auditor_Tier"].isin(["Big 4", "Non-Big 4"])]
    ct_aud = pd.crosstab(aud_known_tier["Auditor_Tier"], aud_known_tier["Opinion_Group"])
    chi2_a, p_a, dof_a, _ = stats.chi2_contingency(ct_aud)
    cramers_va = np.sqrt(chi2_a / (ct_aud.values.sum() * (min(ct_aud.shape) - 1)))
    print(f"  Chi-Square (Big 4 vs Non-Big 4 vs Opinion_Group): chi2={chi2_a:.2f}, dof={dof_a}, p={p_a:.3e}, Cramer's V={cramers_va:.4f}")

    # Chi-Square: Negative Equity vs Opinion_Group
    ct_ne = pd.crosstab(aud["Negative_Equity_Flag"], aud["Opinion_Group"])
    chi2_ne, p_ne, dof_ne, _ = stats.chi2_contingency(ct_ne)
    print(f"  Chi-Square (Negative_Equity_Flag vs Opinion_Group): chi2={chi2_ne:.2f}, p={p_ne:.3e}")
    print("  Negative Equity Non-Olumlu Rate:", aud.groupby("Negative_Equity_Flag")["Is_Non_Olumlu"].agg(["count", "sum", "mean"]).to_dict())

    # 8. Spearman Correlation Matrix among scores & ratios
    print("\n=== SPEARMAN CORRELATIONS ===")
    corr_cols = ["Altman_Z_Score", "Springate_Score", "Zmijewski_Score", "L_Model_Skoru", "Current_Ratio", "ROA_Pct", "Total_Debt_Ratio", "Is_Non_Olumlu"]
    sp = aud[corr_cols].corr(method="spearman")
    print(sp.round(4).to_string())

    # 9. Top Companies with Highest Non-Olumlu Frequency & Persistent Distress
    print("\n=== TOP 15 COMPANIES BY NON-OLUMLU AUDIT COUNT ===")
    comp_top = aud.groupby(["Company_Code", "Company_Name"]).agg(
        Audited_Periods=("Period_Key", "count"),
        Non_Olumlu_Count=("Is_Non_Olumlu", "sum"),
        High_Distress_Periods=("Is_High_Distress", "sum"),
        Latest_Year=("Year", "max"),
        Latest_Altman_Z=("Altman_Z_Score", "last"),
    ).reset_index()
    comp_top["Non_Olumlu_Pct"] = comp_top["Non_Olumlu_Count"] / comp_top["Audited_Periods"] * 100
    print(comp_top.sort_values(["Non_Olumlu_Count", "Non_Olumlu_Pct"], ascending=False).head(15).round(2).to_string(index=False))

    # 10. Lead/Lag Check: Does High Distress in Year t predict Non-Olumlu in Year t+1?
    ann_only = aud[aud["Period_Label"] == "Yıllık"].sort_values(["Company_Code", "Year"]).copy()
    ann_only["Prev_High_Distress"] = ann_only.groupby("Company_Code")["Is_High_Distress"].shift(1)
    ann_only["Prev_Year"] = ann_only.groupby("Company_Code")["Year"].shift(1)
    consec = ann_only[(ann_only["Year"] - ann_only["Prev_Year"] == 1) & ann_only["Prev_High_Distress"].notna()]
    print(f"\n=== ANNUAL LEAD-LAG CHECK (Year t Distress -> Year t+1 Audit Opinion, n={len(consec)}) ===")
    print(consec.groupby("Prev_High_Distress")["Is_Non_Olumlu"].agg(["count", "sum", lambda s: s.mean() * 100]).rename(columns={"<lambda_0>": "Non_Olumlu_Rate_Pct"}).round(2))


if __name__ == "__main__":
    main()
