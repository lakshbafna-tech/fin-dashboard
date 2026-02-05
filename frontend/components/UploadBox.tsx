"use client";
import { useRef } from "react";

export default function UploadBox({ onFile }: { onFile: (f: File) => void }) {
  const ref = useRef<HTMLInputElement>(null);

  return (
    <div className="border border-neutral-800 rounded-2xl p-6 bg-neutral-900/40">
      <div className="flex items-center justify-between gap-4">
        <div>
          <div className="text-lg font-semibold">Upload financials</div>
          <div className="text-sm text-neutral-400">Excel (.xlsx/.csv) or text-based PDF</div>
        </div>
        <button
          onClick={() => ref.current?.click()}
          className="px-4 py-2 rounded-xl bg-neutral-100 text-neutral-900 font-medium"
        >
          Choose file
        </button>
      </div>

      <input
        ref={ref}
        type="file"
        accept=".xlsx,.csv,.pdf"
        className="hidden"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) onFile(f);
        }}
      />
    </div>
  );
}
