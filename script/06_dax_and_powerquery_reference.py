"""
DAX Measures and Power Query M Reference for Reproducibility
Project: Turkish Corporate Distress & Audit Opinion Analysis
"""

# ==============================================================================
# POWER QUERY (M) EXPRESSIONS FOR STAR SCHEMA TABLES
# ==============================================================================

M_FACT = r'''
let
    Source = Csv.Document(File.Contents("D:\Business_Intelligence_Datasets\03. Power BI\12_Turkish Corporate Distress & Audit Opinion Analysis\dataset\fact_financial_distress_audit.csv"),[Delimiter=",", Columns=53, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
        {"Company_Code", type text},
        {"Period_Key", type text},
        {"Auditor_Key", type text},
        {"Donem", type text},
        {"Year", Int64.Type},
        {"Quarter_Num", Int64.Type},
        {"Period_Label", type text},
        {"Period_Date", type date},
        {"Total_Assets", type number},
        {"Total_Liabilities", type number},
        {"Total_Equity", type number},
        {"Working_Capital", type number},
        {"Revenue", type number},
        {"Net_Income", type number},
        {"Total_Debt_Ratio", type number},
        {"Equity_Ratio", type number},
        {"Negative_Equity_Flag", Int64.Type},
        {"Net_Loss_Flag", Int64.Type},
        {"Current_Ratio", type number},
        {"ROA_Pct", type number},
        {"ROE_Pct", type number},
        {"Altman_Z_Score", type number},
        {"Springate_Score", type number},
        {"Zmijewski_Score", type number},
        {"L_Model_Skoru", type number},
        {"Distress_Signal_Count", Int64.Type},
        {"Is_High_Distress", Int64.Type},
        {"Is_Audited", Int64.Type},
        {"Is_Non_Olumlu", Int64.Type},
        {"Reporting_Lag_Days", type number}
    }, "en-US")
in
    ChangedTypes
'''

# ==============================================================================
# DAX MEASURES (DEFINED IN SEMANTIC MODEL)
# ==============================================================================

DAX_MEASURES = r'''
Total Laporan Valid = COUNTROWS(fact_financial_distress_audit)

Jumlah Perusahaan = DISTINCTCOUNT(fact_financial_distress_audit[Company_Code])

Laporan Diaudit = CALCULATE(COUNTROWS(fact_financial_distress_audit), fact_financial_distress_audit[Is_Audited] = 1)

Laporan Non-Olumlu = CALCULATE(COUNTROWS(fact_financial_distress_audit), fact_financial_distress_audit[Is_Non_Olumlu] = 1)

Rasio Opini Non-Olumlu (%) = DIVIDE([Laporan Non-Olumlu], [Laporan Diaudit], 0)

Laporan Risiko Tinggi = CALCULATE(COUNTROWS(fact_financial_distress_audit), fact_financial_distress_audit[Is_High_Distress] = 1)

Tingkat Risiko Tinggi (%) = DIVIDE([Laporan Risiko Tinggi], [Total Laporan Valid], 0)

Median Altman Z = MEDIAN(fact_financial_distress_audit[Altman_Z_Score])

Median Springate = MEDIAN(fact_financial_distress_audit[Springate_Score])

Median Zmijewski = MEDIAN(fact_financial_distress_audit[Zmijewski_Score])

Median L-Model = MEDIAN(fact_financial_distress_audit[L_Model_Skoru])

Median Rasio Lancar = MEDIAN(fact_financial_distress_audit[Current_Ratio])

Median ROA (%) = MEDIAN(fact_financial_distress_audit[ROA_Pct])

Median Jeda Pelaporan (Hari) = MEDIAN(fact_financial_distress_audit[Reporting_Lag_Days])

Rasio Ekuitas Negatif (%) = DIVIDE(SUM(fact_financial_distress_audit[Negative_Equity_Flag]), [Total Laporan Valid], 0)
'''
