-- ============================================================
-- Sales & Revenue Performance – SQL Analysis
-- Dataset : 09_Sales_Revenue_Performance.xlsx | Sheet: 2_CLEANED_DATA
-- Engine  : DuckDB / PostgreSQL compatible
-- Table   : sales_pipeline
-- ============================================================

-- ── NORMALIZATION CTE ─────────────────────────────────────────────────────────
/*
WITH norm AS (
    SELECT *,
        -- Fix pipeline stage typo
        CASE WHEN Pipeline_Stage = 'Closedwon' THEN 'Closed Won'
             ELSE Pipeline_Stage END AS stage_clean,
        -- Normalize region variants
        CASE
            WHEN Region IN ('Ho Chi Minh','Mien Nam') THEN 'South Region'
            WHEN Region = 'Mien Bac'                  THEN 'North Region'
            ELSE Region
        END AS region_clean,
        -- Flag invalid Industry rows (numeric values in Industry field)
        CASE WHEN REGEXP_MATCHES(Industry, '^[0-9.]+$') THEN 'INVALID'
             ELSE Industry END AS industry_clean,
        -- Clip negative discounts
        GREATEST("Discount_%", 0) AS discount_clean
    FROM sales_pipeline
)
*/

-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 01 | Overall Pipeline KPIs
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Pipeline_Stage = 'Closedwon' THEN 'Closed Won' ELSE Pipeline_Stage END AS stage_clean,
        CASE WHEN Region IN ('Ho Chi Minh','Mien Nam') THEN 'South Region'
             WHEN Region = 'Mien Bac' THEN 'North Region' ELSE Region END AS region_clean
    FROM sales_pipeline
)
SELECT
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won_deals,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost_deals,
    SUM(CASE WHEN Deal_Status = 'Open' THEN 1 ELSE 0 END)             AS open_deals,
    -- Win rate: Won / (Won + Lost), excludes Open
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END), 0) * 100
    , 1)                                                               AS win_rate_pct,
    ROUND(SUM(CASE WHEN Deal_Status = 'Won' THEN Net_Revenue_VND ELSE 0 END) / 1e9, 2)
                                                                       AS won_revenue_B_VND,
    ROUND(SUM(CASE WHEN Deal_Status = 'Open' THEN Contract_Value_VND ELSE 0 END) / 1e9, 2)
                                                                       AS open_pipeline_B_VND,
    ROUND(AVG(CASE WHEN Deal_Status = 'Won' THEN Net_Revenue_VND END) / 1e6, 1)
                                                                       AS avg_won_deal_M_VND,
    ROUND(AVG(CASE WHEN Deal_Status = 'Won' THEN Sales_Cycle_Days END), 1)
                                                                       AS avg_won_cycle_days,
    ROUND(AVG(CASE WHEN Deal_Status = 'Won' THEN "Gross_Margin_%" END), 1)
                                                                       AS avg_gross_margin_pct,
    ROUND(AVG(NPS_Score), 1)                                           AS avg_nps_score,
    ROUND(AVG(Customer_Satisfaction), 2)                               AS avg_csat
FROM norm;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 02 | Win Rate by Deal Size Tier
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Deal_Size_Tier,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0) * 100
    , 1)                                                               AS win_rate_pct,
    ROUND(SUM(CASE WHEN Deal_Status = 'Won' THEN Net_Revenue_VND ELSE 0 END) / 1e9, 2)
                                                                       AS won_revenue_B,
    ROUND(AVG(Sales_Cycle_Days), 1)                                    AS avg_cycle_days,
    ROUND(AVG("Gross_Margin_%"), 1)                                    AS avg_margin_pct,
    ROUND(AVG(GREATEST("Discount_%", 0)), 1)                           AS avg_discount_pct
FROM sales_pipeline
GROUP BY Deal_Size_Tier
ORDER BY win_rate_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 03 | Regional Performance
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Region IN ('Ho Chi Minh','Mien Nam') THEN 'South Region'
             WHEN Region = 'Mien Bac' THEN 'North Region' ELSE Region END AS region_clean
    FROM sales_pipeline
)
SELECT
    region_clean,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_pct,
    ROUND(SUM(Net_Revenue_VND) / 1e9, 2)                               AS total_rev_B,
    ROUND(AVG("Gross_Margin_%"), 1)                                    AS avg_margin_pct,
    ROUND(AVG(Sales_Cycle_Days), 1)                                    AS avg_cycle_days
FROM norm
GROUP BY region_clean
ORDER BY win_rate_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 04 | Product Win Rate & Revenue Ranking
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Product_Name,
    Product_Category,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) / COUNT(*) * 100
    ,1)                                                                AS win_rate_all_pct,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_wl_pct,
    ROUND(SUM(Net_Revenue_VND) / 1e9, 2)                               AS total_rev_B,
    ROUND(AVG("Gross_Margin_%"), 1)                                    AS avg_margin_pct,
    ROUND(AVG(Sales_Cycle_Days), 1)                                    AS avg_cycle_days
FROM sales_pipeline
GROUP BY Product_Name, Product_Category
ORDER BY total_rev_B DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 05 | Lead Source Effectiveness
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Lead_Source,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_pct,
    ROUND(SUM(Net_Revenue_VND) / 1e9, 2)                               AS total_rev_B,
    ROUND(AVG(Sales_Cycle_Days), 1)                                    AS avg_cycle_days,
    ROUND(AVG(NPS_Score), 1)                                           AS avg_nps
FROM sales_pipeline
GROUP BY Lead_Source
ORDER BY win_rate_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 06 | Quarterly Performance Trend
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Quarter,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) / COUNT(*) * 100
    ,1)                                                                AS win_rate_all_pct,
    ROUND(SUM(Net_Revenue_VND) / 1e9, 2)                               AS total_rev_B,
    ROUND(AVG("Gross_Margin_%"), 1)                                    AS avg_margin_pct,
    ROUND(AVG(Sales_Cycle_Days), 1)                                    AS avg_cycle_days
FROM sales_pipeline
GROUP BY Quarter
ORDER BY Quarter;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 07 | Industry Performance
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN REGEXP_MATCHES(Industry, '^[0-9.]+$') THEN 'INVALID'
             ELSE Industry END AS industry_clean
    FROM sales_pipeline
)
SELECT
    industry_clean,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_pct,
    ROUND(SUM(Net_Revenue_VND) / 1e9, 2)                               AS total_rev_B,
    ROUND(AVG("Gross_Margin_%"), 1)                                    AS avg_margin_pct
FROM norm
WHERE industry_clean != 'INVALID'
GROUP BY industry_clean
ORDER BY total_rev_B DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 08 | Lost Deal Analysis – Root Cause
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Lost_Reason,
    COUNT(*)                                                           AS lost_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1)                AS pct_of_lost,
    ROUND(AVG(Contract_Value_VND) / 1e6, 1)                           AS avg_deal_size_M,
    ROUND(AVG(Sales_Cycle_Days), 1)                                    AS avg_days_before_loss
FROM sales_pipeline
WHERE Deal_Status = 'Lost'
  AND Lost_Reason IS NOT NULL
GROUP BY Lost_Reason
ORDER BY lost_count DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 09 | Sales Rep Leaderboard
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Sales_Rep,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_pct,
    ROUND(SUM(CASE WHEN Deal_Status='Won' THEN Net_Revenue_VND ELSE 0 END)/1e9,2)
                                                                       AS won_revenue_B,
    ROUND(AVG("Gross_Margin_%"),1)                                     AS avg_margin_pct,
    ROUND(AVG(NPS_Score),1)                                            AS avg_nps
FROM sales_pipeline
GROUP BY Sales_Rep
ORDER BY won_revenue_B DESC
LIMIT 15;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 10 | NPS & CSAT by Region
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Region IN ('Ho Chi Minh','Mien Nam') THEN 'South Region'
             WHEN Region = 'Mien Bac' THEN 'North Region' ELSE Region END AS region_clean
    FROM sales_pipeline
)
SELECT
    region_clean,
    ROUND(AVG(NPS_Score), 1)             AS avg_nps,
    ROUND(AVG(Customer_Satisfaction), 2) AS avg_csat,
    SUM(CASE WHEN NPS_Score >= 9 THEN 1 ELSE 0 END)  AS promoters,
    SUM(CASE WHEN NPS_Score < 7  THEN 1 ELSE 0 END)  AS detractors,
    SUM(CASE WHEN Customer_Satisfaction < 3 THEN 1 ELSE 0 END) AS low_csat_count
FROM norm
GROUP BY region_clean
ORDER BY avg_nps DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 11 | Enterprise Deal Deep-Dive (12.9% Win Rate)
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Product_Name,
    COUNT(*)                                                           AS total,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) / COUNT(*) * 100
    ,1)                                                                AS win_rate_pct,
    ROUND(AVG(CASE WHEN Deal_Status = 'Won' THEN Net_Revenue_VND END)/1e6,1)
                                                                       AS avg_won_deal_M,
    ROUND(AVG(Sales_Cycle_Days),1)                                     AS avg_cycle_days
FROM sales_pipeline
WHERE Deal_Size_Tier = 'Enterprise'
GROUP BY Product_Name
ORDER BY win_rate_pct DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 12 | Open Pipeline Risk Assessment
-- ────────────────────────────────────────────────────────────────────────────
WITH norm AS (
    SELECT *,
        CASE WHEN Pipeline_Stage = 'Closedwon' THEN 'Closed Won' ELSE Pipeline_Stage END AS stage_clean
    FROM sales_pipeline
    WHERE Deal_Status = 'Open'
)
SELECT
    stage_clean,
    Deal_Size_Tier,
    COUNT(*)                                          AS deal_count,
    ROUND(SUM(Contract_Value_VND) / 1e9, 2)          AS pipeline_B_VND,
    ROUND(AVG(Win_Probability_), 1)                   AS avg_win_prob_pct,
    ROUND(SUM(Contract_Value_VND * Win_Probability_ / 100.0) / 1e9, 2)
                                                      AS weighted_pipeline_B
FROM norm
GROUP BY stage_clean, Deal_Size_Tier
ORDER BY pipeline_B_VND DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 13 | Discount vs Win Rate Correlation
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN "Discount_%" < 5   THEN '0-5%'
        WHEN "Discount_%" < 10  THEN '5-10%'
        WHEN "Discount_%" < 15  THEN '10-15%'
        ELSE '15%+'
    END AS discount_band,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_pct,
    ROUND(AVG("Gross_Margin_%"), 1)                                    AS avg_margin_pct,
    ROUND(AVG(GREATEST("Discount_%", 0)), 1)                           AS avg_discount_pct
FROM sales_pipeline
GROUP BY discount_band
ORDER BY MIN("Discount_%");


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 14 | Upsell & Renewal Opportunity Assessment
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Upsell_Opportunity,
    Contract_Renewed,
    COUNT(*)                                          AS deal_count,
    ROUND(SUM(Net_Revenue_VND) / 1e9, 2)              AS total_rev_B,
    ROUND(AVG(Customer_Satisfaction), 2)              AS avg_csat,
    ROUND(AVG(NPS_Score), 1)                          AS avg_nps,
    SUM(CASE WHEN Deal_Status = 'Won' THEN 1 ELSE 0 END) AS won_count
FROM sales_pipeline
GROUP BY Upsell_Opportunity, Contract_Renewed
ORDER BY deal_count DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 15 | Sales Cycle Bands – Volume & Win Rate
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN Sales_Cycle_Days <= 30  THEN '≤30 days'
        WHEN Sales_Cycle_Days <= 60  THEN '31-60 days'
        WHEN Sales_Cycle_Days <= 90  THEN '61-90 days'
        WHEN Sales_Cycle_Days <= 120 THEN '91-120 days'
        ELSE '>120 days'
    END AS cycle_band,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) / COUNT(*) * 100
    ,1)                                                                AS win_rate_all_pct,
    ROUND(AVG(Contract_Value_VND)/1e6, 1)                              AS avg_deal_size_M,
    ROUND(AVG("Gross_Margin_%"), 1)                                    AS avg_margin_pct
FROM sales_pipeline
GROUP BY cycle_band
ORDER BY MIN(Sales_Cycle_Days);


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 16 | New vs Existing Customer Win Rate
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Is_New_Customer,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_pct,
    ROUND(AVG(Contract_Value_VND)/1e6,1)                               AS avg_contract_M,
    ROUND(AVG(Sales_Cycle_Days),1)                                     AS avg_cycle_days,
    ROUND(AVG(Customer_Satisfaction),2)                                AS avg_csat
FROM sales_pipeline
GROUP BY Is_New_Customer;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 17 | Manager Performance Comparison
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Manager,
    COUNT(*)                                                           AS total_deals,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN Deal_Status IN ('Won','Lost') THEN 1.0 ELSE 0 END),0)*100
    ,1)                                                                AS win_rate_pct,
    ROUND(SUM(CASE WHEN Deal_Status='Won' THEN Net_Revenue_VND ELSE 0 END)/1e9,2)
                                                                       AS won_rev_B,
    ROUND(AVG(NPS_Score),1)                                            AS avg_nps,
    COUNT(DISTINCT Sales_Rep)                                          AS team_size
FROM sales_pipeline
GROUP BY Manager
ORDER BY won_rev_B DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 18 | Mobile App Development – Win Rate Paradox
-- Top revenue product but only 8.9% win rate
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Product_Name,
    Deal_Size_Tier,
    COUNT(*)                                                           AS total,
    SUM(CASE WHEN Deal_Status = 'Won'  THEN 1 ELSE 0 END)             AS won,
    SUM(CASE WHEN Deal_Status = 'Lost' THEN 1 ELSE 0 END)             AS lost,
    SUM(CASE WHEN Deal_Status = 'Open' THEN 1 ELSE 0 END)             AS open,
    ROUND(
        SUM(CASE WHEN Deal_Status = 'Won' THEN 1.0 ELSE 0 END) / COUNT(*) * 100
    ,1)                                                                AS win_rate_all_pct,
    ROUND(AVG(Contract_Value_VND)/1e6,1)                               AS avg_contract_M,
    ROUND(SUM(Net_Revenue_VND)/1e9,2)                                  AS total_rev_B
FROM sales_pipeline
WHERE Product_Name = 'Mobile App Development'
GROUP BY Product_Name, Deal_Size_Tier
ORDER BY total DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 19 | Data Quality – Invalid Industry Rows
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Transaction_ID    AS Deal_ID,
    Sales_Rep,
    Industry          AS raw_industry_value,
    Net_Revenue_VND,
    Deal_Status,
    '⚠ Numeric value in Industry field' AS issue
FROM sales_pipeline
WHERE REGEXP_MATCHES(Industry, '^[0-9.]+$')
ORDER BY Net_Revenue_VND DESC;
-- NOTE: Use Deal_ID column name; 13 rows have Gross_Margin_% values
-- accidentally stored in the Industry column.
-- Correct approach: use the actual Deal_ID field from the table.

SELECT
    Deal_ID,
    Sales_Rep,
    Industry          AS raw_industry_value,
    Net_Revenue_VND,
    Deal_Status,
    '⚠ Numeric value in Industry field' AS issue
FROM sales_pipeline
WHERE TRY_CAST(Industry AS DOUBLE) IS NOT NULL
ORDER BY Net_Revenue_VND DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- QUERY 20 | Data Quality Summary
-- ────────────────────────────────────────────────────────────────────────────
SELECT 'Total deals' AS metric, COUNT(*) AS value FROM sales_pipeline
UNION ALL
SELECT 'Invalid Industry (numeric)', SUM(CASE WHEN TRY_CAST(Industry AS DOUBLE) IS NOT NULL THEN 1 ELSE 0 END) FROM sales_pipeline
UNION ALL
SELECT 'Negative Discount_%', SUM(CASE WHEN "Discount_%" < 0 THEN 1 ELSE 0 END) FROM sales_pipeline
UNION ALL
SELECT 'Region name variants (non-standard)', SUM(CASE WHEN Region IN ('Ho Chi Minh','Mien Bac','Mien Nam') THEN 1 ELSE 0 END) FROM sales_pipeline
UNION ALL
SELECT 'Pipeline Stage typo (Closedwon)', SUM(CASE WHEN Pipeline_Stage = 'Closedwon' THEN 1 ELSE 0 END) FROM sales_pipeline
UNION ALL
SELECT 'Negative NPS Score', SUM(CASE WHEN NPS_Score < 0 THEN 1 ELSE 0 END) FROM sales_pipeline
UNION ALL
SELECT 'Missing Lost_Reason (among Lost)', (SELECT COUNT(*) FROM sales_pipeline WHERE Deal_Status='Lost' AND Lost_Reason IS NULL) FROM sales_pipeline LIMIT 1
UNION ALL
SELECT 'Open deals with no follow-up date', SUM(CASE WHEN Deal_Status='Open' AND Next_Follow_Up_Date IS NULL THEN 1 ELSE 0 END) FROM sales_pipeline
ORDER BY metric;
