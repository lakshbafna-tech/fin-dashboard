from typing import List, Dict, Any, Literal
import pandas as pd

Tone = Literal["conservative", "aggressive"]

def _to_numeric(x):
    if x is None:
        return None
    s = str(x).replace(",", "").replace("₹", "").strip()
    try:
        return float(s)
    except:
        return None

def generate_insights(tone: Tone, statement_type: str, rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    df = pd.DataFrame(rows) if rows else pd.DataFrame()
    bullets = []
    flags = []

    numeric_cols = []
    for c in df.columns:
        if c.lower() in ["line_item", "particulars", "particular", "account", "name"]:
            continue
        vals = df[c].head(50).tolist()
        nums = [n for n in (_to_numeric(v) for v in vals) if n is not None]
        if len(vals) > 0 and len(nums) / len(vals) >= 0.3:
            numeric_cols.append(c)

    def tone_wrap(msg: str) -> str:
        if tone == "conservative":
            return msg
        return msg.replace("may", "likely").replace("could", "will").replace("consider", "you should")

    if df.empty:
        return {
            "summary": tone_wrap("I couldn’t extract a usable table from the file. If it’s a scanned PDF, we need OCR."),
            "bullets": [],
            "flags": ["No structured table extracted."]
        }

    line_item_col = None
    for c in df.columns:
        if c.lower() in ["line_item", "particulars", "particular", "account", "name"]:
            line_item_col = c
            break
    if line_item_col is None:
        line_item_col = df.columns[0]

    if statement_type == "pnl":
        li = df[line_item_col].astype(str).str.lower()

        def find_value(keyword_list):
            mask = li.apply(lambda s: any(k in s for k in keyword_list))
            if not mask.any() or not numeric_cols:
                return None
            col = numeric_cols[-1]
            vals = df.loc[mask, col].map(_to_numeric).dropna()
            return float(vals.iloc[0]) if len(vals) else None

        revenue = find_value(["revenue", "sales", "turnover", "income"])
        expenses = find_value(["expense", "expenditure", "operating cost", "total expenses"])
        net_profit = find_value(["net profit", "profit for the year", "profit after tax", "pat"])

        if revenue is not None and net_profit is not None and revenue != 0:
            margin = (net_profit / revenue) * 100.0
            bullets.append(tone_wrap(f"Net profit margin is approximately {margin:.1f}% based on extracted totals."))
            if margin < 8:
                flags.append(tone_wrap("Margin looks low — check pricing, discounts, and fixed overhead absorption."))
            if margin > 20:
                bullets.append(tone_wrap("Strong margin — protect it by monitoring overhead creep and receivables."))

        if revenue is not None and expenses is not None:
            if expenses > revenue:
                flags.append(tone_wrap("Expenses exceed revenue in the extracted data — verify mapping or period columns."))
            else:
                bullets.append(tone_wrap("Revenue is higher than total expenses in the extracted totals (healthy structure)."))

        if not bullets:
            bullets.append(tone_wrap("P&L parsed. Add a second period column to unlock YoY/QoQ change insights."))

    elif statement_type == "balance_sheet":
        li = df[line_item_col].astype(str).str.lower()

        def find_value(keyword_list):
            mask = li.apply(lambda s: any(k in s for k in keyword_list))
            if not mask.any() or not numeric_cols:
                return None
            col = numeric_cols[-1]
            vals = df.loc[mask, col].map(_to_numeric).dropna()
            return float(vals.iloc[0]) if len(vals) else None

        assets = find_value(["total assets"])
        liabilities = find_value(["total liabilities"])

        if assets is not None and liabilities is not None and assets != 0:
            lev = (liabilities / assets) * 100.0
            bullets.append(tone_wrap(f"Liabilities are about {lev:.1f}% of assets (rough leverage indicator)."))
            if lev > 70:
                flags.append(tone_wrap("High leverage signal — review debt schedule and interest coverage."))
        else:
            bullets.append(tone_wrap("Balance sheet parsed. For deeper insights, map: Debtors, Inventory, Creditors, Debt, Cash."))

    else:
        bullets.append(tone_wrap("Statement type is unclear. If you label the file as P&L or Balance Sheet, insights improve."))

    summary = tone_wrap("Here are insights based strictly on the extracted table (no numbers invented).")
    return {"summary": summary, "bullets": bullets[:8], "flags": flags[:6]}
