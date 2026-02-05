import io
import re
import pandas as pd
import pdfplumber
from typing import Tuple, List, Dict, Any

NUM_RE = re.compile(r"([-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?|[-+]?\d+(?:\.\d+)?)$")

def detect_statement_type(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ["profit & loss", "profit and loss", "statement of profit", "income statement", "nett profit", "purchase accounts"]):
        return "pnl"
    if any(k in t for k in ["balance sheet", "assets", "liabilities", "equity", "share capital"]):
        return "balance_sheet"
    return "unknown"

def clean_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(axis=0, how="all").dropna(axis=1, how="all")
    df.columns = [str(c).strip() for c in df.columns]
    if len(df.columns) > 0 and (df.columns[0].lower().startswith("unnamed") or df.columns[0] == ""):
        df = df.rename(columns={df.columns[0]: "line_item"})
    return df

def _to_number(x: Any):
    if x is None:
        return None
    s = str(x).replace("₹", "").replace(",", "").strip()
    try:
        return float(s)
    except:
        return None

def parse_excel(file_bytes: bytes, filename: str) -> Tuple[pd.DataFrame, str]:
    ext = filename.lower().split(".")[-1]
    if ext == "csv":
        df = pd.read_csv(io.BytesIO(file_bytes))
    else:
        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=0, engine="openpyxl")
    df = clean_df(df)
    sample_text = " ".join(df.columns.astype(str).tolist()) + " " + " ".join(df.head(5).astype(str).values.flatten().tolist())
    stype = detect_statement_type(sample_text)
    return df, stype

def _extract_pairs_from_line(line: str) -> List[Dict[str, Any]]:
    # A line in your PDF often contains TWO pairs: "<name> <amount>    <name> <amount>"
    # We'll split by 2+ spaces and parse each segment separately.
    parts = re.split(r"\s{2,}", line.strip())
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        m = re.search(r"(.*?)([-+]?\d[\d,]*\.?\d*)$", p)
        if m:
            name = m.group(1).strip()
            val = _to_number(m.group(2))
            if name and val is not None:
                out.append({"name": name, "value": val})
    return out

def parse_pdf_pnl_text(file_bytes: bytes) -> Tuple[pd.DataFrame, str]:
    # Text-first parser tuned for your Profit & Loss format (two-column layout).
    lines: List[str] = []
    full_text = ""

    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages[:10]:
            txt = page.extract_text() or ""
            full_text += "\n" + txt
            for ln in txt.split("\n"):
                ln = ln.strip()
                if ln:
                    lines.append(ln)

    stype = detect_statement_type(full_text)
    if stype != "pnl":
        return pd.DataFrame(), stype

    # Section tracking
    section = "unknown"
    section_markers = {
        "opening stock": "opening_stock",
        "purchase accounts": "purchases",
        "direct expenses": "direct_expenses",
        "indirect expenses": "indirect_expenses",
        "sales accounts": "revenue",
        "indirect incomes": "indirect_incomes",
        "closing stock": "closing_stock",
        "nett profit": "net_profit",
        "net profit": "net_profit",
        "total": "total",
    }

    records = []
    for ln in lines:
        lnl = ln.lower()

        # update section if marker appears as a standalone label in line
        for k, v in section_markers.items():
            if k in lnl:
                section = v
                break

        for pair in _extract_pairs_from_line(ln):
            name_l = pair["name"].lower()
            # refine bucket based on the pair itself (stronger than current section)
            bucket = section
            for k, v in section_markers.items():
                if name_l == k or k in name_l:
                    bucket = v
                    break
            records.append({
                "bucket": bucket,
                "line_item": pair["name"],
                "value": pair["value"],
            })

    df = pd.DataFrame(records)
    if df.empty:
        return df, stype

    # Remove obvious headers/addresses
    drop_contains = ["profit & loss", "nishant export", "cochin", "puthenthode", "1-apr-25", "31-dec-25", "particulars"]
    mask = df["line_item"].astype(str).str.lower().apply(lambda s: any(dc in s for dc in drop_contains))
    df = df.loc[~mask].reset_index(drop=True)

    # De-duplicate exact repeats (common due to page headers)
    df = df.drop_duplicates(subset=["bucket", "line_item", "value"])

    return df, stype

def parse_pdf_text_tables(file_bytes: bytes) -> Tuple[pd.DataFrame, str]:
    # Try table extraction; if it yields nothing useful, fall back to the tuned text parser.
    all_rows = []
    sample_text = ""

    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages[:10]:
            sample_text += " " + (page.extract_text() or "")
            tables = page.extract_tables() or []
            for tb in tables:
                for r in tb:
                    all_rows.append(r)

    stype = detect_statement_type(sample_text)

    if stype == "pnl":
        df_text, _ = parse_pdf_pnl_text(file_bytes)
        if not df_text.empty:
            return clean_df(df_text), "pnl"

    if not all_rows:
        return pd.DataFrame(), stype

    max_len = max(len(r) for r in all_rows)
    norm = [r + [None] * (max_len - len(r)) for r in all_rows]
    df = pd.DataFrame(norm)

    header = df.iloc[0].astype(str).str.lower().tolist()
    if any("particular" in h or "note" in h or "amount" in h or "total" in h for h in header):
        df.columns = [str(x).strip() if x else f"col_{i}" for i, x in enumerate(df.iloc[0].tolist())]
        df = df.iloc[1:].reset_index(drop=True)
    else:
        df.columns = [f"col_{i}" for i in range(df.shape[1])]

    df = clean_df(df)
    return df, stype
