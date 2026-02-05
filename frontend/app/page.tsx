"use client";

import { useEffect, useState } from "react";
import UploadBox from "@/components/UploadBox";
import DataTable from "@/components/DataTable";
import Charts from "@/components/Charts";
import ToneToggle from "@/components/ToneToggle";
import KpiCards from "@/components/KpiCards";
import { ParsedTable, Tone, Insights, PnlAnalysis } from "@/lib/types";

export default function Home() {
  const [data, setData] = useState<ParsedTable | null>(null);
  const [tone, setTone] = useState<Tone>("conservative");
  const [insights, setInsights] = useState<Insights | null>(null);
  const [analysis, setAnalysis] = useState<PnlAnalysis | null>(null);
  const [includeCapitalGains, setIncludeCapitalGains] = useState(true);
  const [loading, setLoading] = useState(false);

  async function onFile(file: File) {
    setLoading(true);
    setInsights(null);
    setAnalysis(null);

    const fd = new FormData();
    fd.append("file", file);

    const res = await fetch("/api/upload", { method: "POST", body: fd });
    const parsed = await res.json();
    setData(parsed);

    if (parsed?.rows?.length) {
      // P&L analysis (numbers)
      const an = await fetch("/api/analyze", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          statement_type: parsed.statement_type,
          rows: parsed.rows,
          include_capital_gains: includeCapitalGains,
        }),
      });
      setAnalysis(await an.json());

      // AI-style insights (tone)
      const ir = await fetch("/api/insights", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          tone,
          statement_type: parsed.statement_type,
          rows: parsed.rows,
        }),
      });
      setInsights(await ir.json());
    }

    setLoading(false);
  }

  async function refreshAll() {
    if (!data?.rows?.length) return;

    const an = await fetch("/api/analyze", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        statement_type: data.statement_type,
        rows: data.rows,
        include_capital_gains: includeCapitalGains,
      }),
    });
    setAnalysis(await an.json());

    const ir = await fetch("/api/insights", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        tone,
        statement_type: data.statement_type,
        rows: data.rows,
      }),
    });
    setInsights(await ir.json());
  }

  // auto refresh when toggles change (if data present)
  useEffect(() => {
    if (data?.rows?.length) refreshAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tone, includeCapitalGains]);

  return (
    <main className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Financial Analyzer</h1>
          <p className="text-neutral-400 text-sm">
            Upload Excel/PDF → P&amp;L dashboard → AI insights (tone toggle). Indirect incomes shown separately.
          </p>
        </div>

        <div className="flex flex-col sm:flex-row gap-3 sm:items-center">
          <label className="flex items-center gap-2 text-sm text-neutral-300">
            <input
              type="checkbox"
              checked={includeCapitalGains}
              onChange={(e) => setIncludeCapitalGains(e.target.checked)}
            />
            Include capital gains in Net Profit (toggle)
          </label>
          <ToneToggle tone={tone} setTone={setTone} />
        </div>
      </div>

      <UploadBox onFile={onFile} />

      {loading && <div className="text-neutral-400">Parsing…</div>}

      {analysis?.ok && <KpiCards a={analysis} />}

      {data && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <DataTable data={data} />
          <div className="space-y-4">
            <Charts data={data} />

            <div className="border border-neutral-800 rounded-2xl p-4 bg-neutral-900/40">
              <div className="flex items-center justify-between">
                <div className="text-sm font-semibold">AI Insights</div>
                <button className="text-sm px-3 py-1 rounded-xl border border-neutral-700" onClick={refreshAll}>
                  Refresh
                </button>
              </div>

              {!insights && <div className="text-neutral-500 text-sm mt-2">No insights yet.</div>}

              {insights && (
                <div className="mt-3 space-y-3">
                  <div className="text-neutral-200">{insights.summary}</div>

                  {insights.bullets?.length > 0 && (
                    <ul className="list-disc ml-5 text-neutral-200 space-y-1">
                      {insights.bullets.map((b, i) => (
                        <li key={i}>{b}</li>
                      ))}
                    </ul>
                  )}

                  {insights.flags?.length > 0 && (
                    <div className="mt-2">
                      <div className="text-sm font-semibold text-neutral-300">Flags</div>
                      <ul className="list-disc ml-5 text-neutral-300 space-y-1">
                        {insights.flags.map((f, i) => (
                          <li key={i}>{f}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>

            {analysis && !analysis.ok && (
              <div className="border border-neutral-800 rounded-2xl p-4 bg-neutral-900/40 text-sm text-neutral-300">
                Couldn’t compute P&amp;L metrics: {analysis.error}
              </div>
            )}
          </div>
        </div>
      )}
    </main>
  );
}
