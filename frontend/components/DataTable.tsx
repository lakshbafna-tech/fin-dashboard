"use client";
import { ParsedTable } from "@/lib/types";

export default function DataTable({ data }: { data: ParsedTable }) {
  if (!data.columns?.length) return null;

  return (
    <div className="border border-neutral-800 rounded-2xl overflow-hidden">
      <div className="px-4 py-3 bg-neutral-900 flex justify-between">
        <div className="text-sm text-neutral-300">
          Detected: <span className="font-semibold">{data.statement_type}</span>
        </div>
        <div className="text-sm text-neutral-500">{data.rows.length} rows</div>
      </div>
      <div className="overflow-auto max-h-[420px]">
        <table className="min-w-full text-sm">
          <thead className="sticky top-0 bg-neutral-950">
            <tr>
              {data.columns.map((c) => (
                <th key={c} className="text-left px-3 py-2 border-b border-neutral-800 text-neutral-300">
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.rows.map((r, i) => (
              <tr key={i} className="odd:bg-neutral-900/30">
                {data.columns.map((c) => (
                  <td key={c} className="px-3 py-2 border-b border-neutral-900/40 text-neutral-100">
                    {String(r[c] ?? "")}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
