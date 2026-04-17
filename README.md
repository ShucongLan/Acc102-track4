# US Financial Analyzer

A Streamlit web app for exploring financial performance of US-listed companies, built on WRDS Compustat data (2015–2023).

**Assignment: Track 4 — Interactive Data Analysis Tool**

---

## Setup

```bash
pip install -r requirements.txt
python3 start.py
```

> `start.py` 会自动创建 `.streamlit/config.toml` 主题配置，然后启动应用。
> 请勿直接运行 `streamlit run app.py`，否则侧边栏样式可能显示异常。

The app reads from `data/financial_data.csv` directly.

---

## Pages

| Page | What it shows |
|------|--------------|
| Market Overview | Sector treemap, revenue top 20, market-wide KPI trends |
| Company Analysis | Per-company KPIs, balance sheet, YoY growth, comparison mode |
| Sector Comparison | Rankings, box plots, cross-sector trend lines |
| Profitability | ROE/ROA bubble chart, heatmap, DuPont decomposition |
| Solvency & Liquidity | Current ratio and debt/equity distributions and trends |
| Growth Trends | CAGR calculator, growth distribution, growth vs profit quadrant |
| Health Score | Altman Z-Score gauge, 6-axis radar chart, peer comparison |
| Data Explorer | Filterable table, CSV export, custom chart builder |

---

## Data

- **Source:** WRDS Compustat North America Fundamentals Annual (`comp.funda`)
- **Coverage:** ~7,800 US-listed companies, fiscal years 2015–2023
- **File:** `data/financial_data.csv`

---

## Metrics Computed

| Metric | Formula |
|--------|---------|
| ROE | Net Income / Shareholders' Equity |
| ROA | Net Income / Total Assets |
| Net Margin | Net Income / Revenue |
| EBITDA Margin | EBITDA / Revenue |
| Current Ratio | Current Assets / Current Liabilities |
| Debt-to-Equity | Total Debt / Shareholders' Equity |
| Asset Turnover | Revenue / Total Assets |
| Revenue Growth | (Revenue_t − Revenue_{t-1}) / \|Revenue_{t-1}\| |
| Altman Z-Score | 1.2X₁ + 1.4X₂ + 3.3X₃ + 0.6X₄ + 1.0X₅ |

---

## Stack

- Python 3.10 / Streamlit / Plotly / Pandas
