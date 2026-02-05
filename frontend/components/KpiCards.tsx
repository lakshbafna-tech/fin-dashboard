"use client";
import { PnlAnalysis } from "@/lib/types";
import { formatINR, formatPct } from "@/lib/utils";

function Card({ title, value, sub }: { title: string; value: string; sub?: string }) {
  return (
    <div className="border border-neutral-800 rounded-2xl p-4 bg-neutral-900/40">
      <div className="text-sm text-neutral-400">{title}</div>
      <div className="text-xl font-semibold mt-1">{value}</div>
      {sub && <div className="text-sm text-neutral-500 mt-1">{sub}</div>}
    </div>
  );
}

export default function KpiCards({ a }: { a: PnlAnalysis }) {
  if (!a?.ok) return null;

  return (
    <div className="grid grid-cols-2 lg:grid-cols-3 gap-4">
      <Card title="Revenue (Operating)" value={formatINR(a.revenue)} />
      <Card
        title="Gross Profit"
        value={formatINR(a.gross_profit)}
        sub={`GM: ${formatPct(a.margins?.gross_margin_pct ?? null)}`}
      />
      <Card
        title="EBITDA (approx)"
        value={formatINR(a.ebitda)}
        sub={`EBITDA%: ${formatPct(a.margins?.ebitda_margin_pct ?? null)}`}
      />
      <Card
        title="Operating Profit"
        value={formatINR(a.operating_profit)}
        sub={`OP%: ${formatPct(a.margins?.operating_margin_pct ?? null)}`}
      />
      <Card title="Indirect Incomes (separate)" value={formatINR(a.indirect_incomes)} />
      <Card
        title="Net Profit"
        value={formatINR(a.net_profit_reported ?? a.net_profit_calculated)}
        sub={
          a.net_profit_reported !== null && a.net_profit_reported !== undefined
            ? `Reported NP%: ${formatPct(a.margins?.net_margin_pct_reported ?? null)}`
            : `Calc NP%: ${formatPct(a.margins?.net_margin_pct_calc ?? null)}`
        }
      />
    </div>
  );
}
