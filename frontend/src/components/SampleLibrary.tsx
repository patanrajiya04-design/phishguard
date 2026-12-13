import { motion } from "framer-motion";
import { useEffect, useState } from "react";
import { listSamples } from "../api";
import type { Sample } from "../types";
import { VerdictBadge } from "../verdict";

export default function SampleLibrary({ onRun }: { onRun: (id: string) => void }) {
  const [samples, setSamples] = useState<Sample[]>([]);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    listSamples().then(setSamples).catch(() => setFailed(true));
  }, []);

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="font-mono text-2xl font-bold text-accent">Sample library</h1>
        <p className="mt-1 text-sm text-gray-400">Fake emails with example domains. The badge is the verdict we expect.</p>
      </div>
      {failed && <p role="alert" className="text-sm text-bad">Could not load samples. Is the API running?</p>}
      <ul className="grid gap-3 sm:grid-cols-2">
        {samples.map((s, i) => (
          <motion.li
            key={s.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.06 }}
            className="flex flex-col justify-between gap-3 rounded-lg border border-edge bg-panel p-4"
          >
            <div>
              <div className="flex items-start justify-between gap-2">
                <h2 className="font-mono text-sm font-bold">{s.title}</h2>
                <VerdictBadge verdict={s.expected_verdict} />
              </div>
              <p className="mt-2 text-xs text-gray-400">{s.description}</p>
            </div>
            <button onClick={() => onRun(s.id)} className="self-start rounded border border-accent/60 px-3 py-1.5 font-mono text-xs font-bold text-accent hover:bg-accent/10">
              RUN ANALYSIS
            </button>
          </motion.li>
        ))}
      </ul>
    </div>
  );
}
