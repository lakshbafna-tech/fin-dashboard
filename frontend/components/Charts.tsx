"use client";
import { ParsedTable } from "@/lib/types";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

export default function Charts({ data }: { data: ParsedTable }) {
  if (!data.rows?.length) return null;

  // Prefer bucketed rows from PDF parser: {bucket,line_item,value}
  const hasBucketed = data.columns.includes("bucket") && data.columns.includes("line_item") && data.columns.includes("value");
  if (!hasBucketed) return null;

  // Aggregate by bucket
  const bucketMap: Record<string, number> = {};
  for (const r of data.rows) {
    const b = String(r["bucket"] ?? "unknown");
    const v = Number(r["value"] ?? 0);
    if (!Number.isFinite(v)) continue;
    bucketMap[b] = (bucketMap[b] ?? 0) + v;
  }

  const chartData = Object.entries(bucketMap).map(([name, value]) => ({ name, value }));

  return (
    <div className="border border-neutral-800 rounded-2xl p-4 bg-neutral-900/40">
      <div className="text-sm text-neutral-400 mb-2">Bucket totals</div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData}>
            <XAxis dataKey="name" tick={{ fill: "white", fontSize: 11 }} interval={0} />
            <YAxis tick={{ fill: "white", fontSize: 11 }} />
            <Tooltip />
            <Bar dataKey="value" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
