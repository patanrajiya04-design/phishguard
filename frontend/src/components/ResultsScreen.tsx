import { motion, useReducedMotion } from "framer-motion";
import { Download, Paperclip, Link2 } from "lucide-react";
import type { Report } from "../types";
import ScoreGauge from "./ScoreGauge";

function exportJson(report: Report) {
  const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `phishguard-${report.analysis_id}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

export default function ResultsScreen({ report, onAgain }: { report: Report; onAgain: () => void }) {
  const reduce = useReducedMotion();
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <section className="rounded-lg border border-edge bg-panel p-6">
        <ScoreGauge score={report.score} verdict={report.verdict} />
        <dl className="mt-4 grid gap-x-6 gap-y-1 text-center font-mono text-xs text-gray-400 sm:grid-cols-3">
          <div><dt className="inline">sender: </dt><dd className="inline text-gray-200">{report.sender_domain || "unknown"}</dd></div>
          <div><dt className="inline">id: </dt><dd className="inline text-gray-200">{report.analysis_id}</dd></div>
          <div><dt className="inline">findings: </dt><dd className="inline text-gray-200">{report.findings.length}</dd></div>
        </dl>
        {report.subject && <p className="mt-3 truncate text-center font-mono text-sm text-gray-300">“{report.subject}”</p>}
      </section>

      <section aria-labelledby="findings-h">
        <h2 id="findings-h" className="mb-3 font-mono text-sm font-bold tracking-wider text-accent">FINDINGS</h2>
        {report.findings.length === 0 ? (
          <p className="rounded-lg border border-edge bg-panel p-4 text-sm text-gray-300">
            No rules triggered. That does not guarantee the email is safe, see Limitations in the README.
          </p>
        ) : (
          <ul className="space-y-3">
            {report.findings.map((f, i) => (
              <motion.li
                key={`${f.rule_id}-${i}`}
                initial={reduce ? false : { opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: reduce ? 0 : 0.5 + i * 0.15, duration: 0.3 }}
                className="rounded-lg border border-edge bg-panel p-4"
              >
                <div className="flex items-start justify-between gap-3">
                  <h3 className="font-mono text-sm font-bold">{f.title}</h3>
                  <span className="shrink-0 rounded bg-bad/10 px-2 py-0.5 font-mono text-xs font-bold text-bad">+{f.points} pts</span>
                </div>
                <p className="mt-2 break-words font-mono text-xs text-gray-200"><span className="text-accent">FOUND </span>{f.what}</p>
                <p className="mt-1 text-xs text-gray-400"><span className="font-mono text-accent">WHY </span>{f.why}</p>
              </motion.li>
            ))}
          </ul>
        )}
      </section>

      {(report.urls.length > 0 || report.attachments.length > 0) && (
        <section className="rounded-lg border border-edge bg-panel p-4 font-mono text-xs">
          {report.urls.length > 0 && (
            <>
              <h2 className="mb-2 flex items-center gap-2 font-bold text-accent"><Link2 size={14} aria-hidden /> URLS (DEFANGED, NOT CLICKABLE)</h2>
              <ul className="mb-3 space-y-1 break-all text-gray-300">{report.urls.map((u) => <li key={u}>{u}</li>)}</ul>
            </>
          )}
          {report.attachments.length > 0 && (
            <>
              <h2 className="mb-2 flex items-center gap-2 font-bold text-accent"><Paperclip size={14} aria-hidden /> ATTACHMENTS (NOT OPENED)</h2>
              <ul className="space-y-1 break-all text-gray-300">{report.attachments.map((a) => <li key={a}>{a}</li>)}</ul>
            </>
          )}
        </section>
      )}

      <div className="flex flex-wrap gap-3">
        <button onClick={() => exportJson(report)} className="flex items-center gap-2 rounded bg-accent px-4 py-2 font-mono text-sm font-bold text-bg hover:brightness-110">
          <Download size={16} aria-hidden /> EXPORT JSON
        </button>
        <button onClick={onAgain} className="rounded border border-edge px-4 py-2 font-mono text-sm hover:border-accent">
          ANALYZE ANOTHER
        </button>
      </div>
    </div>
  );
}
