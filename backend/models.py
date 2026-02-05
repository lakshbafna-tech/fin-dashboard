from pydantic import BaseModel
from typing import List, Optional, Literal, Dict, Any

Tone = Literal["conservative", "aggressive"]

class ParsedTable(BaseModel):
    statement_type: str  # "pnl" | "balance_sheet" | "unknown"
    period: Optional[str] = None
    columns: List[str]
    rows: List[Dict[str, Any]]

class InsightRequest(BaseModel):
    tone: Tone
    statement_type: str
    rows: List[Dict[str, Any]]
