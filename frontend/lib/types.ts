export type Tone = "conservative" | "aggressive";

export type ParsedTable = {
  statement_type: "pnl" | "balance_sheet" | "unknown" | string;
  period?: string | null;
  columns: string[];
  rows: Record<string, any>[];
};

export type Insights = {
  summary: string;
  bullets: string[];
  flags: string[];
};

export type PnlAnalysis = {
  ok: boolean;
  include_capital_gains?: boolean;
  revenue?: number;
  opening_stock?: number;
  purchases?: number;
  closing_stock?: number;
  direct_expenses?: number;
  indirect_expenses?: number;
  cogs?: number;
  gross_profit?: number;
  ebitda?: number;
  operating_profit?: number;
  indirect_incomes?: number;
  capital_gains?: number;
  non_operating_total?: number;
  net_profit_calculated?: number;
  net_profit_reported?: number | null;
  margins?: {
    gross_margin_pct?: number | null;
    ebitda_margin_pct?: number | null;
    operating_margin_pct?: number | null;
    net_margin_pct_calc?: number | null;
    net_margin_pct_reported?: number | null;
  };
  error?: string;
};
