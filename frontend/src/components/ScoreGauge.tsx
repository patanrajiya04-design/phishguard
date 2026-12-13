import { animate, useReducedMotion } from "framer-motion";
import { useEffect, useState } from "react";
import type { Verdict } from "../types";
import { VERDICTS } from "../verdict";

const R = 70;
const CIRC = 2 * Math.PI * R;

// A ring that fills while the number counts up from 0 to the score.
export default function ScoreGauge({ score, verdict }: { score: number; verdict: Verdict }) {
  const reduce = useReducedMotion();
  const [value, setValue] = useState(reduce ? score : 0);
  const { color, Icon, label } = VERDICTS[verdict];

  useEffect(() => {
    if (reduce) return setValue(score);
    const controls = animate(0, score, { duration: 1.4, ease: "easeOut", onUpdate: (v) => setValue(Math.round(v)) });
    return () => controls.stop();
  }, [score, reduce]);

  return (
    <div className="relative mx-auto h-44 w-44" role="img" aria-label={`Risk score ${score} out of 100, ${label}`}>
      <svg viewBox="0 0 180 180" className="h-full w-full -rotate-90">
        <circle cx="90" cy="90" r={R} fill="none" stroke="#1f2a3d" strokeWidth="12" />
        <circle
          cx="90" cy="90" r={R} fill="none" stroke={color} strokeWidth="12" strokeLinecap="round"
          strokeDasharray={CIRC} strokeDashoffset={CIRC * (1 - value / 100)}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono text-5xl font-bold" style={{ color }}>{value}</span>
        <span className="font-mono text-[10px] text-gray-400">RISK / 100</span>
        <span className="mt-1 flex items-center gap-1 font-mono text-xs font-bold" style={{ color }}>
          <Icon size={14} aria-hidden /> {label}
        </span>
      </div>
    </div>
  );
}
