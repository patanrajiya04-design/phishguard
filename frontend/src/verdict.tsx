import { ShieldAlert, ShieldCheck, ShieldQuestion } from "lucide-react";
import type { Verdict } from "./types";

// Each verdict has a colour, an icon AND a text label (never colour alone).
export const VERDICTS = {
  Safe: { color: "#22C55E", Icon: ShieldCheck, label: "SAFE" },
  Suspicious: { color: "#F59E0B", Icon: ShieldQuestion, label: "SUSPICIOUS" },
  Malicious: { color: "#EF4444", Icon: ShieldAlert, label: "MALICIOUS" },
} as const;

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  const { color, Icon, label } = VERDICTS[verdict];
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded border px-2 py-0.5 font-mono text-xs font-bold tracking-wider"
      style={{ color, borderColor: color + "66", background: color + "1a" }}
    >
      <Icon size={14} aria-hidden /> {label}
    </span>
  );
}
