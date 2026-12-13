import { motion, useReducedMotion } from "framer-motion";

const STEPS = ["Reading headers", "Checking SPF / DKIM / DMARC", "Inspecting links", "Scanning attachments", "Scoring"];

export default function ScanningScreen() {
  const reduce = useReducedMotion();
  return (
    <div className="mx-auto max-w-xl" role="status" aria-live="polite">
      <div className="relative h-56 overflow-hidden rounded-lg border border-edge bg-panel">
        <div className="space-y-3 p-5 opacity-40" aria-hidden>
          {[80, 60, 90, 45, 70, 55].map((w, i) => (
            <div key={i} className="h-2 rounded bg-gray-600" style={{ width: `${w}%` }} />
          ))}
        </div>
        {/* The scan line moves up and down. With reduced motion it stays in the middle. */}
        <motion.div
          aria-hidden
          className="absolute inset-x-0 h-0.5 bg-accent shadow-[0_0_16px_4px_rgba(34,211,238,0.6)]"
          style={{ top: reduce ? "50%" : 0 }}
          animate={reduce ? undefined : { top: ["0%", "100%", "0%"] }}
          transition={{ duration: 1.8, repeat: Infinity, ease: "easeInOut" }}
        />
      </div>
      <p className="mt-4 font-mono text-sm text-accent">SCANNING…</p>
      <ul className="mt-2 space-y-1 font-mono text-xs text-gray-400">
        {STEPS.map((s) => <li key={s}>› {s}</li>)}
      </ul>
    </div>
  );
}
