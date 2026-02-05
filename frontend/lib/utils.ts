export function formatINR(n?: number | null): string {
  if (n === undefined || n === null || !Number.isFinite(n)) return "—";
  const abs = Math.abs(n);
  // show in Cr for large values
  if (abs >= 1e7) return `₹ ${(n / 1e7).toFixed(2)} Cr`;
  if (abs >= 1e5) return `₹ ${(n / 1e5).toFixed(2)} L`;
  return `₹ ${n.toFixed(0)}`;
}

export function formatPct(n?: number | null): string {
  if (n === undefined || n === null || !Number.isFinite(n)) return "—";
  return `${n.toFixed(1)}%`;
}
