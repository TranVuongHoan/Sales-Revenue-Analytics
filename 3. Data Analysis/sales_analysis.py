"""
Sales & Revenue Performance – EDA Script
Dataset: 09_Sales_Revenue_Performance.xlsx | Sheet: 2_CLEANED_DATA | 500 rows × 42 cols
Charts: 7 matplotlib figures saved to C:\Data Analysis\Output\
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# ── CONFIG ─────────────────────────────────────────────────────────────────────
FILE   = r"C:\Data Analysis\09_Sales_Revenue_Performance.xlsx"
SHEET  = "2_CLEANED_DATA"
OUTDIR = r"C:\Data Analysis\Output"

COLORS = {
    'primary' : '#1a56db',
    'danger'  : '#e02424',
    'warning' : '#ff8c00',
    'success' : '#057a55',
    'neutral' : '#6b7280',
    'light'   : '#e5edff',
    'bg'      : '#f8f9fa',
    'purple'  : '#7e3af2',
}

# ── LOAD & NORMALIZE ───────────────────────────────────────────────────────────
df = pd.read_excel(FILE, sheet_name=SHEET)

df['stage_clean']    = df['Pipeline_Stage'].replace({'Closedwon': 'Closed Won'})
region_map = {'Ho Chi Minh': 'South Region', 'Mien Bac': 'North Region', 'Mien Nam': 'South Region'}
df['region_clean']   = df['Region'].replace(region_map)
df['industry_clean'] = df['Industry'].apply(
    lambda x: x if not str(x).replace('.', '').isnumeric() else 'INVALID')
df['discount_clean'] = df['Discount_%'].clip(lower=0)

month_order = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
df['Month_cat'] = pd.Categorical(df['Month'], categories=month_order, ordered=True)

won  = df[df['Deal_Status'] == 'Won']
lost = df[df['Deal_Status'] == 'Lost']
open_ = df[df['Deal_Status'] == 'Open']


# ── SQ1: Deal Funnel & Win/Loss Overview ──────────────────────────────────────
def sq1_deal_funnel():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Sales Pipeline & Win/Loss Overview', fontsize=16, fontweight='bold')

    # Pie: deal status
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    vals   = [80, 72, 348]
    labels = ['Won\n16.0%', 'Lost\n14.4%', 'Open\n69.6%']
    colors = [COLORS['success'], COLORS['danger'], COLORS['primary']]
    ax.pie(vals, labels=labels, colors=colors,
           startangle=90, wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    ax.set_title('Deal Status Distribution', fontsize=12, fontweight='bold')

    # Bar: pipeline stage funnel
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    stage_order = ['Prospecting', 'Qualification', 'Needs Analysis',
                   'Proposal', 'Negotiation', 'Closed Won', 'Closed Lost']
    stage_counts = df['stage_clean'].value_counts()
    counts = [stage_counts.get(s, 0) for s in stage_order]
    bar_colors = [COLORS['success'] if 'Won' in s else (COLORS['danger'] if 'Lost' in s else COLORS['primary'])
                  for s in stage_order]
    bars = ax2.barh(stage_order, counts, color=bar_colors, edgecolor='white', height=0.6)
    for bar, val in zip(bars, counts):
        ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 str(val), va='center', fontsize=9)
    ax2.set_xlabel('Number of Deals', fontsize=10)
    ax2.set_title('Deals by Pipeline Stage', fontsize=12, fontweight='bold')
    ax2.spines[['top', 'right']].set_visible(False)

    # Bar: win rate by deal size tier
    ax3 = axes[2]
    ax3.set_facecolor(COLORS['bg'])
    tier_data = {'SMB': (16.2, 167), 'Mid-Market': (19.6, 159), 'Enterprise': (12.9, 173)}
    tiers = list(tier_data.keys())
    wr    = [tier_data[t][0] for t in tiers]
    cnts  = [tier_data[t][1] for t in tiers]
    bar_colors2 = [COLORS['danger'] if v < 15 else COLORS['warning'] for v in wr]
    bars3 = ax3.bar(tiers, wr, color=bar_colors2, edgecolor='white', width=0.5)
    ax3.axhline(52.6, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Overall W/(W+L) 52.6%')
    ax3.set_ylabel('Win Rate % (of all deals)', fontsize=10)
    ax3.set_title('Win Rate by Deal Size Tier\n(% of all deals in tier)', fontsize=11, fontweight='bold')
    for bar, val, cnt in zip(bars3, wr, cnts):
        ax3.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                 f'{val}%\n(n={cnt})', ha='center', fontsize=9)
    ax3.legend(fontsize=9)
    ax3.spines[['top', 'right']].set_visible(False)
    ax3.annotate('⚠ Enterprise\n12.9%', xy=(2, 12.9), xytext=(1.5, 18),
                 fontsize=9, color=COLORS['danger'],
                 arrowprops=dict(arrowstyle='->', color=COLORS['danger']))

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\sq1_deal_funnel.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ sq1_deal_funnel.png")


# ── SQ2: Regional Performance ─────────────────────────────────────────────────
def sq2_regional_performance():
    reg = df.groupby('region_clean').agg(
        total  = ('Deal_ID', 'count'),
        won    = ('Deal_Status', lambda x: (x == 'Won').sum()),
        lost   = ('Deal_Status', lambda x: (x == 'Lost').sum()),
        rev    = ('Net_Revenue_VND', 'sum'),
        margin = ('Gross_Margin_%', 'mean'),
        cycle  = ('Sales_Cycle_Days', 'mean')
    ).reset_index()
    reg['win_rate'] = (reg['won'] / (reg['won'] + reg['lost']) * 100).round(1)
    reg['rev_B']    = reg['rev'] / 1e9

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Regional Sales Performance', fontsize=16, fontweight='bold')

    # Win rate by region
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    reg_s = reg.sort_values('win_rate')
    bar_c = [COLORS['success'] if v > 55 else (COLORS['warning'] if v > 45 else COLORS['danger'])
             for v in reg_s['win_rate']]
    bars = ax.barh(reg_s['region_clean'], reg_s['win_rate'], color=bar_c, edgecolor='white', height=0.6)
    ax.axvline(52.6, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg W/(W+L) 52.6%')
    ax.set_xlabel('Win Rate % (Won / Won+Lost)', fontsize=10)
    ax.set_title('Win Rate by Region', fontsize=12, fontweight='bold')
    for bar, val in zip(bars, reg_s['win_rate']):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f'{val}%', va='center', fontsize=10, fontweight='bold')
    ax.legend(fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    # Revenue + avg cycle scatter
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    colors_r = [COLORS['success'], COLORS['warning'], COLORS['success'], COLORS['success']]
    sc = ax2.scatter(reg['cycle'], reg['rev_B'], s=reg['total'] * 4,
                     c=[COLORS['success'] if v > 55 else COLORS['warning'] for v in reg['win_rate']],
                     alpha=0.8, edgecolors='white', linewidth=1.5)
    for _, row in reg.iterrows():
        ax2.annotate(row['region_clean'],
                     (row['cycle'], row['rev_B']),
                     textcoords='offset points', xytext=(8, 4), fontsize=9)
    ax2.set_xlabel('Avg Sales Cycle (Days)', fontsize=10)
    ax2.set_ylabel('Total Revenue (Billion VND)', fontsize=10)
    ax2.set_title('Revenue vs Sales Cycle by Region\n(bubble = deal count)', fontsize=11, fontweight='bold')
    ax2.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\sq2_regional_performance.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ sq2_regional_performance.png")


# ── SQ3: Product Win Rate Analysis ────────────────────────────────────────────
def sq3_product_analysis():
    prod = df.groupby('Product_Name').agg(
        total  = ('Deal_ID', 'count'),
        won    = ('Deal_Status', lambda x: (x == 'Won').sum()),
        rev    = ('Net_Revenue_VND', 'sum'),
        margin = ('Gross_Margin_%', 'mean')
    ).reset_index()
    prod['win_rate'] = (prod['won'] / prod['total'] * 100).round(1)
    prod['rev_B']    = prod['rev'] / 1e9
    prod = prod.sort_values('win_rate', ascending=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 7))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Product Performance Analysis', fontsize=16, fontweight='bold')

    # Win rate by product
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    bar_c = [COLORS['success'] if v > 25 else (COLORS['warning'] if v > 15 else COLORS['danger'])
             for v in prod['win_rate']]
    bars = ax.barh(prod['Product_Name'], prod['win_rate'], color=bar_c, edgecolor='white', height=0.6)
    ax.axvline(16.0, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg win rate 16.0%')
    ax.set_xlabel('Win Rate %', fontsize=10)
    ax.set_title('Win Rate by Product', fontsize=12, fontweight='bold')
    for bar, val in zip(bars, prod['win_rate']):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                f'{val}%', va='center', fontsize=9)
    ax.legend(fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    # Revenue vs win rate scatter
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    bar_c2 = [COLORS['success'] if v > 25 else (COLORS['warning'] if v > 15 else COLORS['danger'])
              for v in prod['win_rate']]
    ax2.scatter(prod['win_rate'], prod['rev_B'], s=prod['total'] * 10,
                c=bar_c2, alpha=0.8, edgecolors='white', linewidth=1.5)
    for _, row in prod.iterrows():
        ax2.annotate(row['Product_Name'].replace(' ', '\n'),
                     (row['win_rate'], row['rev_B']),
                     textcoords='offset points', xytext=(5, 3), fontsize=7.5)
    ax2.axvline(16.0, color=COLORS['neutral'], linestyle='--', alpha=0.5)
    ax2.set_xlabel('Win Rate %', fontsize=10)
    ax2.set_ylabel('Total Revenue (Billion VND)', fontsize=10)
    ax2.set_title('Revenue vs Win Rate\n(bubble = deal count, green = high win rate)', fontsize=11, fontweight='bold')
    ax2.spines[['top', 'right']].set_visible(False)

    # Quadrant labels
    ax2.text(28, 50, '🏆 High Win\nHigh Revenue', fontsize=8, color=COLORS['success'], alpha=0.7)
    ax2.text(5, 50, '⚠ Low Win\nHigh Revenue', fontsize=8, color=COLORS['danger'], alpha=0.7)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\sq3_product_analysis.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ sq3_product_analysis.png")


# ── SQ4: Lead Source Effectiveness ────────────────────────────────────────────
def sq4_lead_source():
    ls = df.groupby('Lead_Source').agg(
        total = ('Deal_ID', 'count'),
        won   = ('Deal_Status', lambda x: (x == 'Won').sum()),
        lost  = ('Deal_Status', lambda x: (x == 'Lost').sum()),
        rev   = ('Net_Revenue_VND', 'sum')
    ).reset_index()
    ls['win_rate'] = (ls['won'] / (ls['won'] + ls['lost']) * 100).round(1)
    ls['rev_B']    = ls['rev'] / 1e9
    ls = ls.sort_values('win_rate', ascending=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Lead Source Effectiveness', fontsize=16, fontweight='bold')

    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    bar_c = [COLORS['success'] if v > 55 else (COLORS['warning'] if v > 48 else COLORS['danger'])
             for v in ls['win_rate']]
    bars = ax.barh(ls['Lead_Source'], ls['win_rate'], color=bar_c, edgecolor='white', height=0.6)
    ax.axvline(52.6, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg W/(W+L) 52.6%')
    ax.set_xlabel('Win Rate % (Won / Won+Lost)', fontsize=10)
    ax.set_title('Win Rate by Lead Source', fontsize=12, fontweight='bold')
    for bar, val in zip(bars, ls['win_rate']):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f'{val}%', va='center', fontsize=9)
    ax.legend(fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    ls_s = ls.sort_values('rev_B', ascending=True)
    ax2.barh(ls_s['Lead_Source'], ls_s['rev_B'], color=COLORS['primary'], edgecolor='white', height=0.6, alpha=0.8)
    ax2.set_xlabel('Total Revenue (Billion VND)', fontsize=10)
    ax2.set_title('Total Revenue by Lead Source', fontsize=12, fontweight='bold')
    for _, row in ls_s.iterrows():
        ax2.text(row['rev_B'] + 0.5, list(ls_s['Lead_Source']).index(row['Lead_Source']),
                 f'{row["rev_B"]:.1f}B', va='center', fontsize=9)
    ax2.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\sq4_lead_source.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ sq4_lead_source.png")


# ── SQ5: Quarterly & Monthly Trend ────────────────────────────────────────────
def sq5_quarterly_trend():
    q = df.groupby('Quarter').agg(
        total  = ('Deal_ID', 'count'),
        won    = ('Deal_Status', lambda x: (x == 'Won').sum()),
        rev    = ('Net_Revenue_VND', 'sum'),
        margin = ('Gross_Margin_%', 'mean')
    ).reset_index().sort_values('Quarter')
    q['win_rate'] = (q['won'] / q['total'] * 100).round(1)
    q['rev_B']    = q['rev'] / 1e9

    m = df.groupby('Month_cat', observed=True).agg(
        total = ('Deal_ID', 'count'),
        won   = ('Deal_Status', lambda x: (x == 'Won').sum())
    ).reset_index()
    m['win_rate'] = (m['won'] / m['total'] * 100).round(1)

    fig, axes = plt.subplots(2, 1, figsize=(14, 9))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Quarterly & Monthly Sales Trends (FY2024)', fontsize=16, fontweight='bold')

    # Top: quarterly revenue + win rate
    ax = axes[0]
    ax2_twin = ax.twinx()
    ax.set_facecolor(COLORS['bg'])
    x = np.arange(len(q))
    bar_c = [COLORS['danger'] if v < 15 else COLORS['warning'] for v in q['win_rate']]
    ax.bar(x, q['rev_B'], color=COLORS['light'], edgecolor=COLORS['primary'],
           width=0.5, label='Revenue (B VND)')
    ax2_twin.plot(x, q['win_rate'], 'o-', color=COLORS['danger'], linewidth=2.5,
                  markersize=8, label='Win Rate %')
    ax.set_xticks(x)
    ax.set_xticklabels(q['Quarter'])
    ax.set_ylabel('Revenue (Billion VND)', fontsize=10, color=COLORS['neutral'])
    ax2_twin.set_ylabel('Win Rate %', fontsize=10, color=COLORS['danger'])
    ax.set_title('Quarterly Revenue & Win Rate – Q4 Win Rate Declining', fontsize=12, fontweight='bold')
    for xi, (rev, wr) in enumerate(zip(q['rev_B'], q['win_rate'])):
        ax.text(xi, rev + 1, f'{rev:.1f}B', ha='center', fontsize=9, color=COLORS['primary'])
        ax2_twin.annotate(f'{wr}%', (xi, wr), textcoords='offset points',
                          xytext=(0, 8), ha='center', fontsize=9, color=COLORS['danger'], fontweight='bold')
    ax.annotate('⚠ Q4 win rate\ndeclining', xy=(3, 12.6), xytext=(2.3, 16),
                fontsize=9, color=COLORS['danger'], xycoords=('data','data'),
                arrowprops=dict(arrowstyle='->', color=COLORS['danger']), transform=ax2_twin.transData)
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2_twin.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)

    # Bottom: monthly win rate
    ax3 = axes[1]
    ax3.set_facecolor(COLORS['bg'])
    months = [str(r['month']) for r in m.to_dict('records')]
    win_rates = [r['win_rate'] for r in m.to_dict('records')]
    bar_c3 = [COLORS['success'] if v > 20 else (COLORS['warning'] if v > 12 else COLORS['danger'])
              for v in win_rates]
    ax3.bar(months, win_rates, color=bar_c3, edgecolor='white', width=0.6)
    ax3.axhline(16.0, color=COLORS['neutral'], linestyle='--', linewidth=1.2, label='Avg 16.0%')
    ax3.set_ylabel('Win Rate %', fontsize=10)
    ax3.set_title('Monthly Win Rate', fontsize=12, fontweight='bold')
    for i, val in enumerate(win_rates):
        ax3.text(i, val + 0.3, f'{val:.0f}%', ha='center', fontsize=8)
    ax3.legend(fontsize=9)
    ax3.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\sq5_quarterly_trend.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ sq5_quarterly_trend.png")


# ── SQ6: Customer Health – NPS & CSAT ─────────────────────────────────────────
def sq6_customer_health():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Customer Health – NPS & Satisfaction', fontsize=16, fontweight='bold')

    # NPS distribution
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    nps = df['NPS_Score']
    promoters  = (nps >= 9).sum()
    passives   = ((nps >= 7) & (nps < 9)).sum()
    detractors = (nps < 7).sum()
    ax.bar(['Promoters\n(≥9)', 'Passives\n(7-8)', 'Detractors\n(<7)'],
           [promoters, passives, detractors],
           color=[COLORS['success'], COLORS['warning'], COLORS['danger']],
           edgecolor='white', width=0.5)
    ax.set_title(f'NPS Distribution\nAvg Score: {nps.mean():.1f}', fontsize=12, fontweight='bold')
    ax.set_ylabel('Count', fontsize=10)
    for i, val in enumerate([promoters, passives, detractors]):
        ax.text(i, val + 1, str(val), ha='center', fontsize=10, fontweight='bold')
    ax.spines[['top', 'right']].set_visible(False)
    ax.text(1.5, max(promoters, passives, detractors) * 0.8,
            f'NPS = {int(promoters - detractors)}\n(avg {nps.mean():.1f})',
            ha='center', fontsize=11, color=COLORS['danger'], fontweight='bold')

    # CSAT distribution
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    csat = df['Customer_Satisfaction']
    ax2.hist(csat, bins=20, color=COLORS['warning'], edgecolor='white', alpha=0.8)
    ax2.axvline(csat.mean(), color=COLORS['danger'], linewidth=2,
                linestyle='--', label=f'Mean {csat.mean():.2f}/5')
    ax2.axvline(3.0, color=COLORS['neutral'], linewidth=1.5,
                linestyle=':', label='Good threshold (3.0)')
    ax2.set_xlabel('Customer Satisfaction Score (1–5)', fontsize=10)
    ax2.set_ylabel('Count', fontsize=10)
    ax2.set_title(f'CSAT Distribution\nMean: {csat.mean():.2f}/5', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=9)
    ax2.spines[['top', 'right']].set_visible(False)

    # CSAT vs Gross Margin scatter
    ax3 = axes[2]
    ax3.set_facecolor(COLORS['bg'])
    ax3.scatter(df['Customer_Satisfaction'], df['Gross_Margin_%'],
                alpha=0.4, color=COLORS['primary'], s=20)
    ax3.axvline(3.0, color=COLORS['neutral'], linestyle='--', alpha=0.7, label='CSAT = 3.0')
    ax3.set_xlabel('Customer Satisfaction (1–5)', fontsize=10)
    ax3.set_ylabel('Gross Margin %', fontsize=10)
    ax3.set_title('CSAT vs Gross Margin', fontsize=12, fontweight='bold')
    ax3.legend(fontsize=9)
    ax3.spines[['top', 'right']].set_visible(False)

    # Highlight low CSAT zone
    ax3.axvspan(1, 2, alpha=0.08, color=COLORS['danger'])
    ax3.text(1.1, 98, 'Low CSAT\nzone', fontsize=8, color=COLORS['danger'], va='top')

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\sq6_customer_health.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ sq6_customer_health.png")


# ── SQ7: Data Quality ─────────────────────────────────────────────────────────
def sq7_data_quality():
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(COLORS['bg'])
    fig.suptitle('Data Quality Report – 09_Sales_Revenue_Performance', fontsize=16, fontweight='bold')

    # Left: issues
    ax = axes[0]
    ax.set_facecolor(COLORS['bg'])
    issues = {
        'Invalid Industry\n(numeric values)': 13,
        'Negative Discount_%':                 9,
        'Region Name Variants':                8,
        'Pipeline Stage Typo\n(Closedwon)':    1,
    }
    bar_c = [COLORS['danger'] if v > 5 else COLORS['warning'] for v in issues.values()]
    bars = ax.barh(list(issues.keys()), list(issues.values()),
                   color=bar_c, edgecolor='white', height=0.5)
    for bar, val in zip(bars, issues.values()):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                str(val), va='center', fontsize=10, fontweight='bold')
    ax.set_xlabel('Count', fontsize=10)
    ax.set_title('Data Quality Issues Found', fontsize=12, fontweight='bold')
    ax.spines[['top', 'right']].set_visible(False)

    # Right: industry sample (valid vs invalid)
    ax2 = axes[1]
    ax2.set_facecolor(COLORS['bg'])
    valid_ind = df[df['industry_clean'] != 'INVALID']['industry_clean'].value_counts().head(5)
    invalid_ind = df[df['industry_clean'] == 'INVALID']
    ind_sample = pd.concat([
        valid_ind.head(5).rename('count').reset_index().rename(columns={'index': 'Industry', 'industry_clean': 'Industry'}),
    ])
    # Simple completeness bar
    fields = ['Deal_ID', 'Sales_Rep', 'Region', 'Industry', 'Product_Name',
              'Net_Revenue_VND', 'Lost_Reason', 'NPS_Score']
    completeness = []
    for f in fields:
        if f == 'Lost_Reason':
            # Lost_Reason only required for lost deals
            lost_df = df[df['Deal_Status'] == 'Lost']
            pct = round((1 - lost_df[f].isna().sum() / len(lost_df)) * 100, 1)
        else:
            pct = round((1 - df[f].isna().sum() / 500) * 100, 1)
        completeness.append(pct)

    bar_c2 = [COLORS['success'] if v >= 95 else (COLORS['warning'] if v >= 70 else COLORS['danger'])
              for v in completeness]
    bars2 = ax2.barh(fields, completeness, color=bar_c2, edgecolor='white', height=0.6)
    ax2.set_xlim(0, 110)
    ax2.axvline(100, color=COLORS['neutral'], linestyle='--', linewidth=1, alpha=0.5)
    ax2.set_xlabel('Completeness %', fontsize=10)
    ax2.set_title('Field Completeness Rate', fontsize=12, fontweight='bold')
    for bar, val in zip(bars2, completeness):
        ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 f'{val:.0f}%', va='center', fontsize=9)
    ax2.spines[['top', 'right']].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUTDIR}\\sq7_data_quality.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ sq7_data_quality.png")


# ── RUN ALL ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Running Sales & Revenue Performance EDA...")
    sq1_deal_funnel()
    sq2_regional_performance()
    sq3_product_analysis()
    sq4_lead_source()
    sq5_quarterly_trend()
    sq6_customer_health()
    sq7_data_quality()
    print("\nAll 7 charts saved to:", OUTDIR)
