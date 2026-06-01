# 💰 Sales & Revenue Performance Analytics

This repository contains a comprehensive analysis of sales pipeline and revenue performance data extracted from `09_Sales_Revenue_Performance.xlsx`. The analysis covers 500 deals across 5 regions, 6 products, and 4 deal stages.

---

## 📁 Repository Structure

| Folder | Contents |
|--------|----------|
| `1. Data Preparation/` | Dataset overview, field descriptions |
| `2. Data Cleaning/` | Data normalization applied |
| `3. Data Analysis/` | 20 SQL queries + 7 Python EDA charts |
| `4. Report Creation/` | Interactive HTML dashboard |

---

## 🔑 Key Findings

- **Enterprise win rate: 12.9%** despite representing 34.6% of pipeline — severe qualification gap
- **Central Highlands: 62.5% win rate** vs North Region: 45.5% — 17-point regional gap
- **Mobile App Development:** highest revenue (52.6B VND) but only 8.9% win rate — pipeline bloat
- **NPS: -3.5, CSAT: 2.71/5** — customer satisfaction critically low
- **13 invalid Industry values** (numeric data in wrong column) corrupting segment reports

---

## 🛠️ Tools Used
- **Python** — pandas, matplotlib
- **SQL** — DuckDB/PostgreSQL compatible
- **HTML/JS/Chart.js** — Interactive dashboard
