"use client";
import { Tone } from "@/lib/types";

export default function ToneToggle({
  tone,
  setTone,
}: {
  tone: Tone;
  setTone: (t: Tone) => void;
}) {
  return (
    <div className="flex gap-2 items-center">
      <span className="text-sm text-neutral-400">AI tone:</span>
      <button
        onClick={() => setTone("conservative")}
        className={`px-3 py-1 rounded-full text-sm border ${
          tone === "conservative" ? "bg-neutral-100 text-neutral-900" : "border-neutral-700 text-neutral-200"
        }`}
      >
        Conservative
      </button>
      <button
        onClick={() => setTone("aggressive")}
        className={`px-3 py-1 rounded-full text-sm border ${
          tone === "aggressive" ? "bg-neutral-100 text-neutral-900" : "border-neutral-700 text-neutral-200"
        }`}
      >
        Aggressive
      </button>
    </div>
  );
}
