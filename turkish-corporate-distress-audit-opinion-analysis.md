# Portfolio Project Data — Turkish Corporate Distress & Audit Opinion Analysis

- **Category:** `data-analysis` (`Data Analytics`)
- **Accent Color:** `emerald`
- **Target Assets Folder:** `public/images/projects/turkish_corporate_distress_audit/`
- **Required Local Images:** `banner.webp`, `slide01.webp` .. `slide15.webp`

## TypeScript Data (`ProjectCaseStudy`)

```typescript
{
  "id": "turkish-corporate-distress-audit-opinion-analysis",
  "code": "PRO-85 // DA-14",
  "title": "Turkish Corporate Distress & Audit Opinion Analysis",
  "category": "data-analysis",
  "categoryLabel": "Data Analytics",
  "year": "2026",
  "status": "Completed",
  "accentColor": "emerald",
  "repoUrl": "https://github.com/weztcy/Turkish-Corporate-Distress-Audit-Opinion-Analysis",
  "license": "MIT License",
  "banner": "/images/projects/turkish_corporate_distress_audit/banner.webp",
  "summary": "Multi-model corporate distress and audit opinion analysis across 560 Turkish public companies (2008–2025 Q3) with Python and Power BI.",
  "projectDescription": "Analyzes 25,724 validated filings across 560 Turkish public issuers (2008–2025 Q3) by triangulating Altman Z, Springate, Zmijewski, and L-Model scores against 12,286 audit opinions in a normalized Star Schema and dark-mode Power BI executive dashboard.",
  "architectureSummary": "Raw KAP & Ratio CSVs -> Python Deduplication & Star Schema ETL -> SciPy Non-Parametric Tests -> Power BI Semantic Model & 15-Slide Deck",
  "techStack": [
    "Python",
    "Pandas",
    "NumPy",
    "SciPy",
    "Power BI",
    "DAX",
    "Power Query",
    "Canva"
  ],
  "telemetryMatrix": {
    "projectType": "Hybrid Data Analytics & BI",
    "targetPlatform": "Power BI Desktop & Python",
    "primaryDomain": "Corporate Distress & Audit Risk",
    "architecturePipeline": "Python ETL to Star Schema BI",
    "testingAndAudit": "Verified",
    "projectStatus": "Completed",
    "projectYear": "2026"
  },
  "dataAnalyticsProjectInfo": {
    "projectType": "Statistical Analysis & Power BI Dashboard",
    "developmentStatus": "Completed",
    "analysisYear": "2026",
    "dataDomain": "Corporate Finance & External Audit",
    "projectCategory": "Data Analytics"
  },
  "dataAnalyticsBusinessContext": "Institutional investors and credit analysts monitoring Turkish public companies often evaluate bankruptcy scores and audit opinions in isolation. Fragmented risk signals and duplicate KAP filings mask early warnings where financial distress, negative equity, and reporting delays precede modified audit opinions.",
  "dataAnalyticsAnalyticalObjectives": [
    {
      "title": "Longitudinal Distress & Audit Mapping",
      "description": "Track annual high-distress prevalence (>= 2/3 distress signals) and Non-Olumlu audit opinion rates across Turkish public companies from 2008 through 2025 Q3.",
      "targetMetric": "High Distress & Non-Olumlu Rate (%)"
    },
    {
      "title": "Composite Risk & Negative Equity Escalation",
      "description": "Quantify how multi-model composite risk tiers (0/3 to 3/3) and negative shareholders' equity escalate modified audit opinion incidence and severity.",
      "targetMetric": "Non-Olumlu Lift by Risk Tier"
    },
    {
      "title": "Model Discrimination & Reporting Timeliness",
      "description": "Test whether Altman Z, Springate, Zmijewski, L-Model, and Reporting Lag Days statistically separate Olumlu filings from Non-Olumlu filings.",
      "targetMetric": "Mann-Whitney U & Rank-Biserial r"
    },
    {
      "title": "Lead-Lag Prediction & Auditor Comparison",
      "description": "Evaluate whether year-t High Distress predicts year-t+1 Non-Olumlu opinions and compare modification rates between Big 4 and Non-Big 4 audit firms.",
      "targetMetric": "t+1 Conversion & Auditor Tier Gap"
    }
  ],
  "dataAnalyticsDatasetOverview": {
    "dataSource": "Turkish Public Disclosure Platform (KAP) Corporate Financials & Audit Disclosures",
    "dataPeriod": "2008 Q1 – 2025 Q3",
    "recordsCount": "25,724 Validated Filings (12,286 Audited)",
    "variablesCount": "53 Analytical Fact Columns (4-Table Star Schema)",
    "description": "Normalized Star Schema built from 46,418 raw KAP rows and 27,298 ratio enrichment rows, spanning 560 unique tickers, 71 fiscal quarters, and 149 independent audit firms with 99.88% balance-sheet identity reconciliation."
  },
  "dataAnalyticsDataPreparation": [
    {
      "step": "01",
      "title": "KAP Notification Deduplication",
      "description": "Collapsed 46,418 raw rows into 29,832 unique (Company Code, Donem) keys by prioritizing non-null opinions, latest submission dates, and highest notification IDs across 66 opinion-conflict groups.",
      "badge": "Deduplication"
    },
    {
      "step": "02",
      "title": "Infinite Ratio & Asset Filtering",
      "description": "Converted 17,052 zero-denominator +/-inf cells across 23 columns to NaN and removed 3,187 NaN-asset plus 921 <=0-asset rows (including 557 unpopulated 2025/12 slots) to isolate 25,724 valid filings.",
      "badge": "Data Hygiene"
    },
    {
      "step": "03",
      "title": "Multi-Source Enrichment & Label Standardization",
      "description": "Merged L-Model scores (23,064 rows), filled 131 missing audit opinions, standardized mixed-case disclaimer labels, and mapped company names across both source datasets.",
      "badge": "Integration"
    },
    {
      "step": "04",
      "title": "Star Schema & Composite Feature Engineering",
      "description": "Modeled 1 fact and 3 dimension tables, engineered Altman/Springate/Zmijewski zone flags, 0/3-to-3/3 Composite Risk Tiers, Big 4 vs Non-Big 4 tiers, and Reporting Lag Days.",
      "badge": "Star Schema"
    }
  ],
  "analyticalMethodology": {
    "summary": "Because financial ratios exhibit heavy-tailed skewness, the methodology combines multi-model bankruptcy triangulation with two-sided Mann-Whitney U tests, Chi-Square independence tests, Spearman rank correlations, and annual lead-lag (t to t+1) transition checks.",
    "methods": [
      {
        "name": "Multi-Model Distress Triangulation",
        "description": "Combined Altman Z (<1.81), Springate (<0.862), and Zmijewski (>0) thresholds into a 0/3-to-3/3 Composite Risk Tier alongside L-Model verification.",
        "badge": "Risk Scoring"
      },
      {
        "name": "Mann-Whitney U & Rank-Biserial Correlation",
        "description": "Evaluated median separation between Olumlu (n=11,077) and Non-Olumlu (n=1,209) filings across distress scores, liquidity, ROA, leverage, and reporting lag.",
        "badge": "Non-Parametric"
      },
      {
        "name": "Chi-Square Independence & Cramer's V",
        "description": "Tested categorical association across Composite Risk Tier, Negative Equity Flag, and Big 4 vs Non-Big 4 Auditor Tier against audit opinion groups.",
        "badge": "Categorical Test"
      },
      {
        "name": "Annual Lead-Lag Transition Analysis",
        "description": "Evaluated 5,212 consecutive annual company pairs to measure whether High Distress in year t increases Non-Olumlu opinion probability in year t+1.",
        "badge": "Predictive Check"
      }
    ]
  },
  "analysisWorkflow": {
    "summary": "End-to-end 10-stage workflow from business framing and raw KAP profiling through Star Schema engineering, statistical testing, Power BI visualization, and executive reporting.",
    "steps": [
      {
        "stepNumber": "01",
        "phase": "Business Framing",
        "title": "Business Understanding & KPI Design",
        "description": "Defined 6 analytical questions, 8 core financial and audit KPIs, stakeholder scope, and non-causal interpretation boundaries."
      },
      {
        "stepNumber": "02",
        "phase": "Data Inspection",
        "title": "Multi-Source Profiling & Quality Audit",
        "description": "Profiled 46,418 primary and 27,298 enrichment rows, uncovering notification duplication, 17,052 +/-inf cells, and 99.88% balance-sheet consistency."
      },
      {
        "stepNumber": "03",
        "phase": "Data Engineering",
        "title": "Cleaning & Star Schema Transformation",
        "description": "Built reproducible Python ETL generating 1 fact and 3 dimension tables with composite risk tiers, auditor groupings, and reporting lag metrics."
      },
      {
        "stepNumber": "04",
        "phase": "Statistical Inference",
        "title": "EDA & Non-Parametric Hypothesis Testing",
        "description": "Executed Mann-Whitney U, Chi-Square, Spearman rank correlations, and annual t -> t+1 lead-lag checks across 12,286 audited filings."
      },
      {
        "stepNumber": "05",
        "phase": "BI & Storytelling",
        "title": "Power BI Dashboard & Executive Deck",
        "description": "Delivered a 16:9 dark-mode Power BI dashboard with 15 validated DAX measures and a 15-slide presentation summarizing findings and action plans."
      }
    ]
  },
  "dataAnalyticsPresentationSlides": [
    {
      "slideNumber": 1,
      "title": "Cover Slide: Turkish Corporate Distress & Audit Opinion Analysis",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide01.webp"
    },
    {
      "slideNumber": 2,
      "title": "Executive Summary",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide02.webp"
    },
    {
      "slideNumber": 3,
      "title": "Business Context & Problem Statement",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide03.webp"
    },
    {
      "slideNumber": 4,
      "title": "Business Objectives & Analytical Questions",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide04.webp"
    },
    {
      "slideNumber": 5,
      "title": "Dataset Overview & Star Schema Architecture",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide05.webp"
    },
    {
      "slideNumber": 6,
      "title": "Data Quality & Data Preparation Pipeline",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide06.webp"
    },
    {
      "slideNumber": 7,
      "title": "Methodology & Composite Risk Approach",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide07.webp"
    },
    {
      "slideNumber": 8,
      "title": "Overall Performance Baseline",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide08.webp"
    },
    {
      "slideNumber": 9,
      "title": "Key Finding I: Risk Escalation & Negative Equity",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide09.webp"
    },
    {
      "slideNumber": 10,
      "title": "Key Finding II: Macro Trends & Early Warning Signals",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide10.webp"
    },
    {
      "slideNumber": 11,
      "title": "Key Finding III: Auditor Disparities & Non-Liquidity Anomalies",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide11.webp"
    },
    {
      "slideNumber": 12,
      "title": "Business Implications & Analytical Limitations",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide12.webp"
    },
    {
      "slideNumber": 13,
      "title": "Strategic Recommendations & Action Plan",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide13.webp"
    },
    {
      "slideNumber": 14,
      "title": "Conclusion & Next Steps",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide14.webp"
    },
    {
      "slideNumber": 15,
      "title": "Appendix: Supporting Statistical Evidence & Definitions",
      "imageUrl": "/images/projects/turkish_corporate_distress_audit/slide15.webp"
    }
  ],
  "dataAnalyticsKeyFindings": [
    {
      "metricValue": "24.57%",
      "metricLabel": "Tier 3/3 Non-Olumlu Rate",
      "title": "4.90x Escalation Across Composite Risk Tiers",
      "description": "High-risk (3/3) filings receive Non-Olumlu opinions at 24.57% versus 5.02% for healthy (0/3) filings (p = 5.03e-112) and account for 66.3% of all Disclaimer and Adverse opinions.",
      "impactTag": "Composite Risk"
    },
    {
      "metricValue": "58.82%",
      "metricLabel": "Negative Equity Non-Olumlu",
      "title": "Capital Impairment Drives 6.85x Opinion Lift",
      "description": "Audited filings with negative equity receive modified opinions 58.82% of the time versus 8.59% for positive-equity filings (Chi-Square = 843.02, p = 2.40e-185).",
      "impactTag": "Solvency Signal"
    },
    {
      "metricValue": "18.76%",
      "metricLabel": "Year t+1 Non-Olumlu Rate",
      "title": "2.97x Predictive Lead-Lag From Year t Distress",
      "description": "Across 5,212 annual issuer pairs, companies flagged as High Distress in year t face an 18.76% probability of Non-Olumlu opinions in year t+1 versus 6.32% for healthy peers.",
      "impactTag": "Early Warning"
    },
    {
      "metricValue": "+11 Days",
      "metricLabel": "Modified Audit Lag Gap",
      "title": "Delayed KAP Filings Signal Opinion Friction",
      "description": "Non-Olumlu reports take a median of 62.0 days to file versus 51.0 days for Olumlu reports (p = 9.47e-67), widening to 69.5 days for Disclaimer and 91.0 days for Adverse opinions.",
      "impactTag": "Timeliness"
    },
    {
      "metricValue": "13.81%",
      "metricLabel": "Non-Big 4 Non-Olumlu Rate",
      "title": "2.78x Auditor Tier Opinion Disparity",
      "description": "Non-Big 4 firms issue 13.81% Non-Olumlu opinions versus 4.97% for Big 4 firms despite comparable client distress (42.14% vs 43.73%), reflecting client-size and governance differences.",
      "impactTag": "Auditor Tier"
    },
    {
      "metricValue": "44.92%",
      "metricLabel": "2025 Q3 High Distress",
      "title": "Recent Distress Rebound From 2023 Low",
      "description": "After easing to 31.22% in 2023, High Distress surged to 34.14% (2024) and 44.92% (2025 Q3) as median ROA compressed from 4.89% (2022) to 0.09% (2025 Q3).",
      "impactTag": "Macro Trend"
    }
  ],
  "recommendationsAndConclusion": {
    "recommendations": [
      {
        "title": "Enforce Composite 3/3 & Negative Equity Triage",
        "action": "Mandate immediate credit and portfolio reviews for issuers flagged at Composite Risk Tier 3/3 or Negative Equity to intercept 66.3% of Disclaimer and Adverse audit cases.",
        "priority": "HIGH"
      },
      {
        "title": "Activate 60-Day Reporting Lag Compliance Alerts",
        "action": "Flag semi-annual and annual filings unsubmitted past 60 days post-period for pre-opinion review, targeting the +11 to +40 day delay signature of modified opinions.",
        "priority": "HIGH"
      },
      {
        "title": "Monitor Year-t High-Distress Issuers Ahead of Audit",
        "action": "Place the 44.92% of issuers classified as High Distress in 2025 Q3 onto active watchlists ahead of 2025/12 full audits given their 2.97x next-year modification rate.",
        "priority": "MEDIUM"
      },
      {
        "title": "Pair Ratio Screening With Governance Due Diligence",
        "action": "Supplement financial scores with legal and ownership checks—especially on Non-Big 4 engagements and non-liquidity anomalies like TRALT, TRENJ, and TRMET.",
        "priority": "MEDIUM"
      },
      {
        "title": "Add BIST Sector Codes & TMS 29 Inflation Flags",
        "action": "Incorporate industry classifications and hyperinflation restatement markers in future data pipelines to calibrate sector-specific Altman Z thresholds.",
        "priority": "STRATEGIC"
      }
    ],
    "conclusion": "Triangulating four distress models across 25,724 validated filings confirms that composite risk, negative equity, and reporting delays strongly signal Non-Olumlu audit risk, transforming fragmented KAP disclosures into an actionable early-warning monitoring system."
  },
  "dataAnalyticsSupportingFiles": [
    {
      "name": "Turkish Corporate Distress & Audit Opinion Analysis.pptx",
      "format": "PPTX"
    },
    {
      "name": "Turkish Corporate Distress Audit Analysis.pbip",
      "format": "PBIP"
    },
    {
      "name": "fact financial distress audit.csv",
      "format": "CSV"
    },
    {
      "name": "04 clean and transform.py",
      "format": "Python"
    },
    {
      "name": "05 eda and analysis.py",
      "format": "Python"
    },
    {
      "name": "07. Data Analysis.md",
      "format": "Markdown"
    }
  ]
}
```
