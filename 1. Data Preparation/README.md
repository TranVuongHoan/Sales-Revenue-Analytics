# 1. Data Preparation

## Dataset Overview

The dataset `09_Sales_Revenue_Performance.xlsx` contains **500 deal records** across **5 sales regions**, **6 product lines**, and **4 deal stages**.

## Data Fields

| Field | Type | Description |
|-------|------|-------------|
| `Deal_ID` | String | Unique deal identifier |
| `Deal_Name` | String | Name of the sales opportunity |
| `Company` | String | Prospect company name |
| `Industry` | String | Client industry vertical |
| `Region` | String | Sales region (5 regions, with normalization needed) |
| `Deal_Stage` | String | Current pipeline stage (Closed Won, Closed Lost, etc.) |
| `Deal_Size_Segment` | String | SMB, Mid-Market, or Enterprise |
| `Product` | String | Product/service being sold |
| `Deal_Value_VND` | Float | Total deal value in VND |
| `Discount_Pct` | Float | Discount applied (%) |
| `Sales_Rep` | String | Responsible sales representative |
| `Close_Date` | Date | Actual or projected close date |
| `Sales_Cycle_Days` | Integer | Days from first contact to close |
| `NPS_Score` | Float | Net Promoter Score |
| `CSAT_Score` | Float | Customer Satisfaction Score (1–5) |
| `Lead_Source` | String | How the lead was acquired |
| `Quarter` | String | Deal quarter (Q1–Q4) |

## Dataset Size

- **Rows:** 500 deal records
- **Total Pipeline Value:** 446.13B VND
- **Won Revenue:** 80.94B VND
- **Regions:** 5
- **Products:** 6
