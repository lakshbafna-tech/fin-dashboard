from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from models import ParsedTable
from parsers import parse_excel, parse_pdf_text_tables
from analysis import pnl_metrics

app = FastAPI(title="Financial Dashboard API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/parse", response_model=ParsedTable)
async def parse_file(file: UploadFile = File(...)):
    data = await file.read()
    name = file.filename or "upload"
    ext = name.lower().split(".")[-1]

    if ext in ["xlsx", "csv"]:
        df, stype = parse_excel(data, name)
    elif ext in ["pdf"]:
        df, stype = parse_pdf_text_tables(data)
    else:
        return ParsedTable(statement_type="unknown", columns=[], rows=[])

    if df is None or df.empty:
        return ParsedTable(statement_type=stype, columns=[], rows=[])

    df = df.head(2000)
    return ParsedTable(
        statement_type=stype,
        columns=list(df.columns),
        rows=df.to_dict(orient="records"),
    )

@app.post("/analyze")
async def analyze(payload: dict):
    # payload: {statement_type, rows, include_capital_gains}
    stype = payload.get("statement_type", "unknown")
    rows = payload.get("rows", [])
    include_cg = bool(payload.get("include_capital_gains", True))

    if stype == "pnl":
        return pnl_metrics(rows, include_capital_gains=include_cg)
    return {"ok": False, "error": "Only P&L analysis implemented in v2."}
