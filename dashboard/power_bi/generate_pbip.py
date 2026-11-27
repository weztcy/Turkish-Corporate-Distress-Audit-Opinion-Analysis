"""
Generates the native Power BI Project (.pbip) with Star Schema SemanticModel (model.bim)
and single-page Dark-Mode Report (report.json) for Power BI Desktop.
"""

import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = ROOT / "dataset"
PBI_DIR = Path(__file__).resolve().parent
PROJECT_NAME = "Turkish_Corporate_Distress_Audit_Analysis"

SM_DIR = PBI_DIR / f"{PROJECT_NAME}.SemanticModel"
RPT_DIR = PBI_DIR / f"{PROJECT_NAME}.Report"
RES_DIR = RPT_DIR / "RegisteredResources"


def make_m_csv(filename: str, types: list[tuple[str, str]]) -> list[str]:
    path_str = str(DATASET_DIR / filename).replace('"', '""')
    type_pairs = ", ".join(f'{{"{col}", {mtype}}}' for col, mtype in types)
    return [
        "let",
        f'    Source = Csv.Document(File.Contents("{path_str}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        f'    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {{{type_pairs}}}, "en-US")',
        "in",
        "    ChangedTypes",
    ]


def build_model_bim() -> dict:
    fact_cols = [
        ("Company_Code", "string", "type text"),
        ("Period_Key", "string", "type text"),
        ("Auditor_Key", "string", "type text"),
        ("Donem", "string", "type text"),
        ("Year", "int64", "Int64.Type"),
        ("Quarter_Num", "int64", "Int64.Type"),
        ("Period_Label", "string", "type text"),
        ("Period_Date", "dateTime", "type date"),
        ("Total_Assets", "double", "type number"),
        ("Current_Assets", "double", "type number"),
        ("Non_Current_Assets", "double", "type number"),
        ("Cash_Equivalents", "double", "type number"),
        ("Short_Term_Liabilities", "double", "type number"),
        ("Long_Term_Liabilities", "double", "type number"),
        ("Total_Liabilities", "double", "type number"),
        ("Total_Equity", "double", "type number"),
        ("Working_Capital", "double", "type number"),
        ("Revenue", "double", "type number"),
        ("Gross_Profit", "double", "type number"),
        ("Operating_Profit", "double", "type number"),
        ("Net_Income", "double", "type number"),
        ("Free_Cash_Flow", "double", "type number"),
        ("Total_Debt_Ratio", "double", "type number"),
        ("Equity_Ratio", "double", "type number"),
        ("Negative_Equity_Flag", "int64", "Int64.Type"),
        ("Net_Loss_Flag", "int64", "Int64.Type"),
        ("Current_Ratio", "double", "type number"),
        ("Quick_Ratio", "double", "type number"),
        ("ROA_Pct", "double", "type number"),
        ("ROE_Pct", "double", "type number"),
        ("EBITDA_Margin_Pct", "double", "type number"),
        ("Net_Margin_Pct", "double", "type number"),
        ("Debt_to_Equity", "double", "type number"),
        ("Financial_Leverage", "double", "type number"),
        ("Net_Debt_to_EBITDA", "double", "type number"),
        ("Altman_Z_Score", "double", "type number"),
        ("Springate_Score", "double", "type number"),
        ("Zmijewski_Score", "double", "type number"),
        ("L_Model_Skoru", "double", "type number"),
        ("Altman_Z_Zone", "string", "type text"),
        ("Springate_Zone", "string", "type text"),
        ("Zmijewski_Zone", "string", "type text"),
        ("Distress_Signal_Count", "double", "type number"),
        ("Composite_Risk_Tier", "string", "type text"),
        ("Is_High_Distress", "double", "type number"),
        ("Audit_Opinion", "string", "type text"),
        ("Opinion_Group", "string", "type text"),
        ("Is_Audited", "int64", "Int64.Type"),
        ("Is_Non_Olumlu", "int64", "Int64.Type"),
        ("Audit_Type", "string", "type text"),
        ("Auditor_Group", "string", "type text"),
        ("Auditor_Tier", "string", "type text"),
        ("Reporting_Lag_Days", "double", "type number"),
    ]

    dim_comp_cols = [
        ("Company_Code", "string", "type text"),
        ("Company_Name", "string", "type text"),
        ("First_Year", "int64", "Int64.Type"),
        ("Last_Year", "int64", "Int64.Type"),
        ("Total_Periods", "int64", "Int64.Type"),
        ("Ever_Non_Olumlu", "int64", "Int64.Type"),
        ("Ever_High_Distress", "double", "type number"),
    ]

    dim_per_cols = [
        ("Period_Key", "string", "type text"),
        ("Donem", "string", "type text"),
        ("Year", "int64", "Int64.Type"),
        ("Quarter_Num", "int64", "Int64.Type"),
        ("Period_Label", "string", "type text"),
        ("Period_Date", "dateTime", "type date"),
        ("Is_Annual", "int64", "Int64.Type"),
        ("Is_Audit_Mandatory_Period", "int64", "Int64.Type"),
    ]

    dim_aud_cols = [
        ("Auditor_Key", "string", "type text"),
        ("Audit_Company_Raw", "string", "type text"),
        ("Auditor_Group", "string", "type text"),
        ("Auditor_Tier", "string", "type text"),
    ]

    def mk_table(name, filename, col_defs, measures=None):
        t = {
            "name": name,
            "columns": [
                {
                    "name": c,
                    "dataType": dtype,
                    "sourceColumn": c,
                    **({"summarizeBy": "none"} if dtype in ("int64", "double") and c in ("Year", "Quarter_Num", "First_Year", "Last_Year", "Is_Annual") else {}),
                }
                for c, dtype, _ in col_defs
            ],
            "partitions": [
                {
                    "name": f"{name}_partition",
                    "mode": "import",
                    "source": {
                        "type": "m",
                        "expression": make_m_csv(filename, [(c, mtype) for c, _, mtype in col_defs]),
                    },
                }
            ],
        }
        if measures:
            t["measures"] = measures
        return t

    measures = [
        {"name": "Total Laporan Valid", "expression": "COUNTROWS(fact_financial_distress_audit)", "formatString": "#,##0"},
        {"name": "Jumlah Perusahaan", "expression": "DISTINCTCOUNT(fact_financial_distress_audit[Company_Code])", "formatString": "#,##0"},
        {"name": "Laporan Diaudit", "expression": "CALCULATE(COUNTROWS(fact_financial_distress_audit), fact_financial_distress_audit[Is_Audited] = 1)", "formatString": "#,##0"},
        {"name": "Laporan Non-Olumlu", "expression": "CALCULATE(COUNTROWS(fact_financial_distress_audit), fact_financial_distress_audit[Is_Non_Olumlu] = 1)", "formatString": "#,##0"},
        {"name": "Rasio Opini Non-Olumlu (%)", "expression": "DIVIDE([Laporan Non-Olumlu], [Laporan Diaudit], 0)", "formatString": "0.00%"},
        {"name": "Laporan Risiko Tinggi", "expression": "CALCULATE(COUNTROWS(fact_financial_distress_audit), fact_financial_distress_audit[Is_High_Distress] = 1)", "formatString": "#,##0"},
        {"name": "Tingkat Risiko Tinggi (%)", "expression": "DIVIDE([Laporan Risiko Tinggi], [Total Laporan Valid], 0)", "formatString": "0.00%"},
        {"name": "Median Altman Z", "expression": "MEDIAN(fact_financial_distress_audit[Altman_Z_Score])", "formatString": "0.00"},
        {"name": "Median Springate", "expression": "MEDIAN(fact_financial_distress_audit[Springate_Score])", "formatString": "0.00"},
        {"name": "Median Zmijewski", "expression": "MEDIAN(fact_financial_distress_audit[Zmijewski_Score])", "formatString": "0.00"},
        {"name": "Median L-Model", "expression": "MEDIAN(fact_financial_distress_audit[L_Model_Skoru])", "formatString": "0.00"},
        {"name": "Median Rasio Lancar", "expression": "MEDIAN(fact_financial_distress_audit[Current_Ratio])", "formatString": "0.00"},
        {"name": "Median ROA (%)", "expression": "MEDIAN(fact_financial_distress_audit[ROA_Pct])", "formatString": "0.00"},
        {"name": "Median Jeda Pelaporan (Hari)", "expression": "MEDIAN(fact_financial_distress_audit[Reporting_Lag_Days])", "formatString": "0.0"},
        {"name": "Rasio Ekuitas Negatif (%)", "expression": "DIVIDE(SUM(fact_financial_distress_audit[Negative_Equity_Flag]), [Total Laporan Valid], 0)", "formatString": "0.00%"},
    ]

    return {
        "name": PROJECT_NAME,
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": [
                mk_table("fact_financial_distress_audit", "fact_financial_distress_audit.csv", fact_cols, measures=measures),
                mk_table("dim_company", "dim_company.csv", dim_comp_cols),
                mk_table("dim_period", "dim_period.csv", dim_per_cols),
                mk_table("dim_auditor", "dim_auditor.csv", dim_aud_cols),
            ],
            "relationships": [
                {
                    "name": "rel_fact_company",
                    "fromTable": "fact_financial_distress_audit",
                    "fromColumn": "Company_Code",
                    "toTable": "dim_company",
                    "toColumn": "Company_Code",
                },
                {
                    "name": "rel_fact_period",
                    "fromTable": "fact_financial_distress_audit",
                    "fromColumn": "Period_Key",
                    "toTable": "dim_period",
                    "toColumn": "Period_Key",
                },
                {
                    "name": "rel_fact_auditor",
                    "fromTable": "fact_financial_distress_audit",
                    "fromColumn": "Auditor_Key",
                    "toTable": "dim_auditor",
                    "toColumn": "Auditor_Key",
                },
            ],
        },
    }


def vid() -> str:
    return uuid.uuid4().hex[:20]


def make_vc(x, y, w, h, z, single_visual: dict) -> dict:
    name = vid()
    cfg = {
        "name": name,
        "layouts": [
            {
                "id": 0,
                "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
            }
        ],
        "singleVisual": single_visual,
    }
    return {
        "x": x,
        "y": y,
        "z": z,
        "width": w,
        "height": h,
        "config": json.dumps(cfg, ensure_ascii=False),
        "filters": "[]",
    }


def col_expr(alias, prop):
    return {"Column": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}}


def meas_expr(alias, prop):
    return {"Measure": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}}


def solid_color(hex_color):
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{hex_color}'"}}}}}


def lit_str(s):
    return {"expr": {"Literal": {"Value": f"'{s}'"}}}


def lit_bool(b):
    return {"expr": {"Literal": {"Value": "true" if b else "false"}}}


def lit_num(n):
    return {"expr": {"Literal": {"Value": f"{n}D"}}}


def make_textbox(x, y, w, h, z, paragraphs: list[list[dict]], bg="#111827", border=True) -> dict:
    sv = {
        "visualType": "textbox",
        "drillFilterOtherVisuals": True,
        "objects": {
            "general": [
                {
                    "properties": {
                        "paragraphs": paragraphs
                    }
                }
            ]
        },
        "vcObjects": {
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color(bg), "transparency": lit_num(0)}}],
            "border": [{"properties": {"show": lit_bool(border), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
    }
    return make_vc(x, y, w, h, z, sv)


def make_card(x, y, w, h, z, measure_name: str, display_title: str, accent_hex="#F8FAFC") -> dict:
    qref = f"fact_financial_distress_audit.{measure_name}"
    sv = {
        "visualType": "card",
        "projections": {"Values": [{"queryRef": qref}]},
        "prototypeQuery": {
            "Version": 2,
            "From": [{"Name": "f", "Entity": "fact_financial_distress_audit", "Type": 0}],
            "Select": [{**meas_expr("f", measure_name), "Name": qref}],
        },
        "drillFilterOtherVisuals": True,
        "objects": {
            "labels": [{"properties": {"color": solid_color(accent_hex), "fontSize": lit_num(22)}}],
            "categoryLabels": [{"properties": {"show": lit_bool(True), "color": solid_color("#94A3B8"), "fontSize": lit_num(9)}}],
        },
        "vcObjects": {
            "title": [{"properties": {"show": lit_bool(True), "text": lit_str(display_title), "fontColor": solid_color("#94A3B8"), "fontSize": lit_num(10)}}],
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
    }
    return make_vc(x, y, w, h, z, sv)


def make_slicer(x, y, w, h, z, table: str, col: str, title: str) -> dict:
    qref = f"{table}.{col}"
    sv = {
        "visualType": "slicer",
        "projections": {"Values": [{"queryRef": qref, "active": True}]},
        "prototypeQuery": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": table, "Type": 0}],
            "Select": [{**col_expr("t", col), "Name": qref}],
        },
        "drillFilterOtherVisuals": True,
        "objects": {
            "data": [{"properties": {"mode": lit_str("Dropdown")}}],
            "header": [{"properties": {"show": lit_bool(True), "text": lit_str(title), "fontColor": solid_color("#94A3B8"), "fontSize": lit_num(9)}}],
            "items": [{"properties": {"fontColor": solid_color("#E2E8F0"), "background": solid_color("#1E293B"), "fontSize": lit_num(9)}}],
        },
        "vcObjects": {
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(6)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
    }
    return make_vc(x, y, w, h, z, sv)


def make_chart(x, y, w, h, z, visual_type: str, title: str,
               cat_table: str, cat_col: str,
               y_measures: list[tuple[str, str]],
               y2_measures: list[tuple[str, str]] | None = None,
               series_table: str | None = None, series_col: str | None = None,
               sort_by_cat: bool = False) -> dict:
    cat_qref = f"{cat_table}.{cat_col}"
    from_list = [{"Name": "c", "Entity": cat_table, "Type": 0}]
    if cat_table != "fact_financial_distress_audit":
        from_list.append({"Name": "f", "Entity": "fact_financial_distress_audit", "Type": 0})
        f_alias = "f"
    else:
        f_alias = "c"

    select_list = [{**col_expr("c", cat_col), "Name": cat_qref}]
    projections = {"Category": [{"queryRef": cat_qref, "active": True}]}

    if series_table and series_col:
        s_alias = "s" if series_table != cat_table else "c"
        if series_table not in (cat_table, "fact_financial_distress_audit"):
            from_list.append({"Name": s_alias, "Entity": series_table, "Type": 0})
        elif series_table == "fact_financial_distress_audit":
            s_alias = f_alias
        s_qref = f"{series_table}.{series_col}"
        select_list.append({**col_expr(s_alias, series_col), "Name": s_qref})
        projections["Series"] = [{"queryRef": s_qref}]

    y_proj_key = "Y"
    projections[y_proj_key] = []
    for m_name, _ in y_measures:
        mq = f"fact_financial_distress_audit.{m_name}"
        select_list.append({**meas_expr(f_alias, m_name), "Name": mq})
        projections[y_proj_key].append({"queryRef": mq})

    if y2_measures:
        projections["Y2"] = []
        for m_name, _ in y2_measures:
            mq = f"fact_financial_distress_audit.{m_name}"
            select_list.append({**meas_expr(f_alias, m_name), "Name": mq})
            projections["Y2"].append({"queryRef": mq})

    order_by = []
    if sort_by_cat:
        order_by.append({"Direction": 1, "Expression": col_expr("c", cat_col)})
    elif y_measures:
        order_by.append({"Direction": 2, "Expression": meas_expr(f_alias, y_measures[0][0])})

    sv = {
        "visualType": visual_type,
        "projections": projections,
        "prototypeQuery": {
            "Version": 2,
            "From": from_list,
            "Select": select_list,
            **({"OrderBy": order_by} if order_by else {}),
        },
        "drillFilterOtherVisuals": True,
        "objects": {
            "legend": [{"properties": {"show": lit_bool(True), "labelColor": solid_color("#CBD5E1"), "fontSize": lit_num(8.5)}}],
            "categoryAxis": [{"properties": {"labelColor": solid_color("#94A3B8"), "fontSize": lit_num(8.5), "showAxisTitle": lit_bool(False)}}],
            "valueAxis": [{"properties": {"labelColor": solid_color("#94A3B8"), "fontSize": lit_num(8.5), "gridlineColor": solid_color("#1E293B"), "showAxisTitle": lit_bool(False)}}],
            "labels": [{"properties": {"show": lit_bool(True), "color": solid_color("#E2E8F0"), "fontSize": lit_num(8)}}],
        },
        "vcObjects": {
            "title": [{"properties": {"show": lit_bool(True), "text": lit_str(title), "fontColor": solid_color("#F1F5F9"), "fontSize": lit_num(11)}}],
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
    }
    return make_vc(x, y, w, h, z, sv)


def make_table(x, y, w, h, z, title: str, cols: list[tuple[str, str, bool]]) -> dict:
    # cols: (table, col_or_measure, is_measure)
    from_list = [{"Name": "c", "Entity": "dim_company", "Type": 0}, {"Name": "f", "Entity": "fact_financial_distress_audit", "Type": 0}]
    select_list = []
    values_proj = []
    for tbl, name, is_m in cols:
        alias = "c" if tbl == "dim_company" else "f"
        qref = f"{tbl}.{name}"
        expr = meas_expr(alias, name) if is_m else col_expr(alias, name)
        select_list.append({**expr, "Name": qref})
        values_proj.append({"queryRef": qref})

    sv = {
        "visualType": "tableEx",
        "projections": {"Values": values_proj},
        "prototypeQuery": {
            "Version": 2,
            "From": from_list,
            "Select": select_list,
            "OrderBy": [{"Direction": 2, "Expression": meas_expr("f", "Laporan Non-Olumlu")}],
        },
        "drillFilterOtherVisuals": True,
        "objects": {
            "grid": [
                {
                    "properties": {
                        "gridVertical": lit_bool(True),
                        "gridVerticalColor": solid_color("#1E293B"),
                        "gridHorizontal": lit_bool(True),
                        "gridHorizontalColor": solid_color("#1E293B"),
                        "outlineColor": solid_color("#1E293B"),
                        "rowPadding": lit_num(3),
                    }
                }
            ],
            "columnHeaders": [
                {
                    "properties": {
                        "fontColor": solid_color("#CBD5E1"),
                        "backColor": solid_color("#1E293B"),
                        "fontSize": lit_num(9),
                    }
                }
            ],
            "values": [
                {
                    "properties": {
                        "fontColorPrimary": solid_color("#E2E8F0"),
                        "backColorPrimary": solid_color("#111827"),
                        "fontColorSecondary": solid_color("#CBD5E1"),
                        "backColorSecondary": solid_color("#0F172A"),
                        "fontSize": lit_num(9),
                    }
                }
            ],
            "total": [{"properties": {"totals": lit_bool(False)}}],
        },
        "vcObjects": {
            "title": [{"properties": {"show": lit_bool(True), "text": lit_str(title), "fontColor": solid_color("#F1F5F9"), "fontSize": lit_num(11)}}],
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
    }
    return make_vc(x, y, w, h, z, sv)


def build_report_json() -> dict:
    visuals = []
    z = 1

    # Header Box (Title in English + Subtitle in Bahasa Indonesia — ZERO tech stack labels!)
    header_paras = [
        {"textRuns": [{"value": "Turkish Corporate Distress & Audit Opinion Analysis", "textStyle": {"fontWeight": "bold", "fontSize": "18pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "Pemantauan Risiko Kebangkrutan & Opini Audit Independen Emiten Publik Turki (2008–2025 Q3 | 560 Perusahaan | 25.724 Laporan Valid)", "textStyle": {"fontSize": "9.5pt", "color": "#94A3B8", "fontFamily": "Segoe UI"}}]},
    ]
    visuals.append(make_textbox(18, 12, 1080, 74, z, header_paras, bg="#111827", border=True))
    z += 1

    # 4 Global Slicers (top right)
    visuals.append(make_slicer(1110, 12, 185, 74, z, "dim_period", "Year", "Tahun")); z += 1
    visuals.append(make_slicer(1305, 12, 195, 74, z, "dim_period", "Period_Label", "Periode")); z += 1
    visuals.append(make_slicer(1510, 12, 190, 74, z, "dim_auditor", "Auditor_Tier", "Tier Auditor")); z += 1
    visuals.append(make_slicer(1710, 12, 192, 74, z, "fact_financial_distress_audit", "Composite_Risk_Tier", "Tingkat Risiko")); z += 1

    # Row 1: 5 KPI Cards (y: 98..206)
    visuals.append(make_card(18, 98, 366, 108, z, "Total Laporan Valid", "Total Laporan Valid", "#38BDF8")); z += 1
    visuals.append(make_card(397, 98, 366, 108, z, "Rasio Opini Non-Olumlu (%)", "Rasio Opini Non-Olumlu", "#EF4444")); z += 1
    visuals.append(make_card(776, 98, 366, 108, z, "Tingkat Risiko Tinggi (%)", "Tingkat Risiko Tinggi (≥2/3)", "#F59E0B")); z += 1
    visuals.append(make_card(1155, 98, 366, 108, z, "Median Altman Z", "Median Altman Z-Score", "#10B981")); z += 1
    visuals.append(make_card(1534, 98, 368, 108, z, "Median Jeda Pelaporan (Hari)", "Median Jeda Pelaporan (Hari)", "#818CF8")); z += 1

    # Row 2: 3 Analytical Charts (y: 218..558)
    visuals.append(make_chart(
        18, 218, 742, 340, z,
        "lineClusteredColumnComboChart",
        "Tren Tahunan: Tingkat Risiko Tinggi (%) & Rasio Opini Non-Olumlu (%)",
        "dim_period", "Year",
        y_measures=[("Tingkat Risiko Tinggi (%)", "Tingkat Risiko Tinggi (%)")],
        y2_measures=[("Rasio Opini Non-Olumlu (%)", "Rasio Opini Non-Olumlu (%)")],
        sort_by_cat=True,
    )); z += 1

    visuals.append(make_chart(
        774, 218, 560, 340, z,
        "clusteredColumnChart",
        "Eskalasi Opini Non-Olumlu (%) menurut Tingkat Risiko Komposit",
        "fact_financial_distress_audit", "Composite_Risk_Tier",
        y_measures=[("Rasio Opini Non-Olumlu (%)", "Rasio Non-Olumlu (%)")],
        sort_by_cat=False,
    )); z += 1

    visuals.append(make_chart(
        1348, 218, 554, 340, z,
        "clusteredBarChart",
        "Komparasi Grup Auditor: Rasio Opini Non-Olumlu (%)",
        "dim_auditor", "Auditor_Group",
        y_measures=[("Rasio Opini Non-Olumlu (%)", "Rasio Non-Olumlu (%)")],
        sort_by_cat=False,
    )); z += 1

    # Row 3: 3 Visuals (y: 570..914)
    visuals.append(make_chart(
        18, 570, 560, 344, z,
        "clusteredColumnChart",
        "Median Skor Distres (Altman Z & Springate) per Opini Audit",
        "fact_financial_distress_audit", "Audit_Opinion",
        y_measures=[("Median Altman Z", "Median Altman Z"), ("Median Springate", "Median Springate")],
        sort_by_cat=False,
    )); z += 1

    visuals.append(make_chart(
        592, 570, 562, 344, z,
        "hundredPercentStackedBarChart",
        "Komposisi Tingkat Risiko Komposit per Jenis Opini Audit",
        "fact_financial_distress_audit", "Audit_Opinion",
        y_measures=[("Total Laporan Valid", "Jumlah Laporan")],
        series_table="fact_financial_distress_audit",
        series_col="Composite_Risk_Tier",
        sort_by_cat=False,
    )); z += 1

    visuals.append(make_table(
        1168, 570, 734, 344, z,
        "Emiten dengan Frekuensi Opini Non-Olumlu Tertinggi",
        [
            ("dim_company", "Company_Code", False),
            ("dim_company", "Company_Name", False),
            ("fact_financial_distress_audit", "Laporan Diaudit", True),
            ("fact_financial_distress_audit", "Laporan Non-Olumlu", True),
            ("fact_financial_distress_audit", "Rasio Opini Non-Olumlu (%)", True),
            ("fact_financial_distress_audit", "Median Altman Z", True),
        ],
    )); z += 1

    # Row 4: Insights & Context Strip (y: 926..1068)
    insight_paras = [
        {"textRuns": [{"value": "Temuan Utama & Rekomendasi Strategis", "textStyle": {"fontWeight": "bold", "fontSize": "10.5pt", "color": "#38BDF8", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Eskalasi Risiko 4,9×: ", "textStyle": {"fontWeight": "bold", "fontSize": "9pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}},
                       {"value": "Laporan Risiko Tinggi (3/3) mencatat rasio Non-Olumlu 24,57% vs 5,02% pada Sehat (p = 5,03e-112); ekuitas negatif melonjakkan risiko menjadi 58,82% (vs 8,59%).", "textStyle": {"fontSize": "9pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Sinyal Dini Tahun Berikutnya & Jeda Pelaporan: ", "textStyle": {"fontWeight": "bold", "fontSize": "9pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}},
                       {"value": "Emiten distres pada tahun t memiliki peluang 18,76% menerima opini Non-Olumlu pada t+1 (2,97× lebih tinggi); jeda pelaporan lebih lambat +11 hari (median 62 vs 51 hari).", "textStyle": {"fontSize": "9pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Kesenjangan Auditor & Aksi: ", "textStyle": {"fontWeight": "bold", "fontSize": "9pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}},
                       {"value": "Non-Big 4 mencatat opini Non-Olumlu 13,81% vs Big 4 4,97%. Prioritaskan penyaringan otomatis pada emiten ≥2 sinyal distres, ekuitas negatif, dan keterlambatan rilis >60 hari.", "textStyle": {"fontSize": "9pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
    ]
    visuals.append(make_textbox(18, 926, 1236, 142, z, insight_paras, bg="#111827", border=True)); z += 1

    context_paras = [
        {"textRuns": [{"value": "Konteks Data, Definisi & Batasan", "textStyle": {"fontWeight": "bold", "fontSize": "10.5pt", "color": "#10B981", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Cakupan: 560 emiten publik Turki (2008–2025 Q3); 46.418 baris mentah dideduplikasi menjadi 25.724 laporan valid (12.286 diaudit, 1.209 Non-Olumlu).", "textStyle": {"fontSize": "8.5pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Indeks Komposit: Gabungan Altman Z (<1,81), Springate (<0,862), dan Zmijewski (>0). Nilai ekstrem/±inf dibersihkan agar median tidak bias.", "textStyle": {"fontSize": "8.5pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Batasan: Asosiasi bersifat deskriptif (non-kausal); sektor industri tidak tersedia, dan Q1/Q3 umumnya tidak wajib audit di regulasi pasar modal Turki.", "textStyle": {"fontSize": "8.5pt", "color": "#94A3B8", "fontFamily": "Segoe UI"}}]},
    ]
    visuals.append(make_textbox(1268, 926, 634, 142, z, context_paras, bg="#111827", border=True)); z += 1

    page_cfg = {
        "objects": {
            "background": [{"properties": {"color": solid_color("#0B1120"), "transparency": lit_num(0)}}],
            "outspace": [{"properties": {"color": solid_color("#0B1120"), "transparency": lit_num(0)}}],
        }
    }

    report_cfg = {
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.53", "type": "SharedResources"},
            "customTheme": {"name": "theme_dark_executive.json", "reportVersionAtImport": "5.53", "type": "RegisteredResources"},
        },
        "layoutOptimization": 0,
        "resourcePackages": [
            {
                "resourcePackage": {
                    "disabled": False,
                    "items": [
                        {
                            "name": "theme_dark_executive.json",
                            "path": "theme_dark_executive.json",
                            "type": 201,
                        }
                    ],
                    "name": "RegisteredResources",
                    "type": 1,
                }
            }
        ],
    }

    return {
        "config": json.dumps(report_cfg, ensure_ascii=False),
        "layoutOptimization": 0,
        "pods": [],
        "resourcePackages": report_cfg["resourcePackages"],
        "sections": [
            {
                "config": json.dumps(page_cfg, ensure_ascii=False),
                "displayName": "Executive Distress & Audit Overview",
                "displayOption": 1,
                "filters": "[]",
                "height": 1080,
                "name": "ReportSectionExecutive01",
                "ordinal": 0,
                "visualContainers": visuals,
                "width": 1920,
            }
        ],
    }


def main():
    SM_DIR.mkdir(parents=True, exist_ok=True)
    RPT_DIR.mkdir(parents=True, exist_ok=True)
    RES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. .pbip file
    pbip = {
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{PROJECT_NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }
    (PBI_DIR / f"{PROJECT_NAME}.pbip").write_text(json.dumps(pbip, indent=2), encoding="utf-8")

    # 2. SemanticModel
    pbism = {"version": "1.0", "settings": {}}
    (SM_DIR / "definition.pbism").write_text(json.dumps(pbism, indent=2), encoding="utf-8")
    (SM_DIR / "model.bim").write_text(json.dumps(build_model_bim(), indent=2, ensure_ascii=False), encoding="utf-8")

    # 3. Report
    pbir = {
        "version": "4.0",
        "datasetReference": {
            "byPath": {"path": f"../{PROJECT_NAME}.SemanticModel"},
            "byConnection": None,
        },
    }
    (RPT_DIR / "definition.pbir").write_text(json.dumps(pbir, indent=2), encoding="utf-8")
    shutil.copyfile(PBI_DIR / "theme_dark_executive.json", RES_DIR / "theme_dark_executive.json")
    (RPT_DIR / "report.json").write_text(json.dumps(build_report_json(), indent=2, ensure_ascii=False), encoding="utf-8")

    print("Generated native Power BI Project (.pbip) at:", PBI_DIR / f"{PROJECT_NAME}.pbip")


if __name__ == "__main__":
    main()
