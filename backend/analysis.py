from typing import Dict, Any, List
import pandas as pd

CAPITAL_GAIN_KEYS = [
    "capital gains", "long term capital", "short term capital", "f&o", "mutual fund", "shares", "etf", "derivatives"
]

def _to_num(x):
    try:
        return float(x)
    except:
        return None

def classify_non_operating(line_item: str) -> str:
    s = (line_item or "").lower()
    if any(k in s for k in CAPITAL_GAIN_KEYS):
        return "capital_gains"
    return "indirect_incomes"

def pnl_metrics(rows: List[Dict[str, Any]], include_capital_gains: bool = True) -> Dict[str, Any]:
    df = pd.DataFrame(rows) if rows else pd.DataFrame()
    if df.empty:
        return {"ok": False, "error": "No rows"}

    # Expect columns: bucket, line_item, value
    for col in ["bucket", "line_item", "value"]:
        if col not in df.columns:
            return {"ok": False, "error": f"Missing column {col}"}

    # Totals per bucket
    def bucket_sum(b):
        return float(df.loc[df["bucket"] == b, "value"].sum())

    revenue = bucket_sum("revenue")
    opening_stock = bucket_sum("opening_stock")
    purchases = bucket_sum("purchases")
    closing_stock = bucket_sum("closing_stock")
    direct_exp = bucket_sum("direct_expenses")
    indirect_exp = bucket_sum("indirect_expenses")  # GST INCLUDED here per your choice A

    # Indirect incomes split
    ind_inc_df = df.loc[df["bucket"] == "indirect_incomes"].copy()
    if not ind_inc_df.empty:
        ind_inc_df["non_op_type"] = ind_inc_df["line_item"].apply(classify_non_operating)
    indirect_incomes = float(ind_inc_df.loc[ind_inc_df.get("non_op_type", "") != "capital_gains", "value"].sum()) if not ind_inc_df.empty else 0.0
    capital_gains = float(ind_inc_df.loc[ind_inc_df.get("non_op_type", "") == "capital_gains", "value"].sum()) if not ind_inc_df.empty else 0.0

    # Net profit line (if present)
    net_profit_lines = df.loc[df["bucket"] == "net_profit", "value"]
    net_profit_reported = float(net_profit_lines.max()) if len(net_profit_lines) else None

    cogs = opening_stock + purchases + direct_exp - closing_stock
    gross_profit = revenue - cogs
    ebitda = gross_profit - indirect_exp
    operating_profit = ebitda

    non_operating = indirect_incomes + (capital_gains if include_capital_gains else 0.0)
    net_profit_calc = operating_profit + non_operating

    def pct(a, b):
        return None if b == 0 else (a / b) * 100.0

    return {
        "ok": True,
        "include_capital_gains": include_capital_gains,
        "revenue": revenue,
        "opening_stock": opening_stock,
        "purchases": purchases,
        "closing_stock": closing_stock,
        "direct_expenses": direct_exp,
        "indirect_expenses": indirect_exp,
        "cogs": cogs,
        "gross_profit": gross_profit,
        "ebitda": ebitda,
        "operating_profit": operating_profit,
        "indirect_incomes": indirect_incomes,
        "capital_gains": capital_gains,
        "non_operating_total": non_operating,
        "net_profit_calculated": net_profit_calc,
        "net_profit_reported": net_profit_reported,
        "margins": {
            "gross_margin_pct": pct(gross_profit, revenue),
            "ebitda_margin_pct": pct(ebitda, revenue),
            "operating_margin_pct": pct(operating_profit, revenue),
            "net_margin_pct_calc": pct(net_profit_calc, revenue),
            "net_margin_pct_reported": pct(net_profit_reported, revenue) if net_profit_reported is not None else None,
        }
    }
