import { AnimatePresence, MotionConfig, motion } from "framer-motion";
import { ShieldCheck } from "lucide-react";
import { useState } from "react";
import { analyzeFile, analyzeSample, analyzeText } from "./api";
import ResultsScreen from "./components/ResultsScreen";
import SampleLibrary from "./components/SampleLibrary";
import ScanningScreen from "./components/ScanningScreen";
import UploadScreen from "./components/UploadScreen";
import type { Report } from "./types";

type Screen = "upload" | "scanning" | "results" | "samples";

const MIN_SCAN_MS = 1500; // show the scan animation even when the API is fast
const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export default function App() {
  const [screen, setScreen] = useState<Screen>("upload");
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState("");

  async function run(job: Promise<Report>) {
    setError("");
    setScreen("scanning");
    try {
      const [result] = await Promise.all([job, wait(MIN_SCAN_MS)]);
      setReport(result);
      setScreen("results");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
      setScreen("upload");
    }
  }

  const tab = (id: Screen, label: string) => (
    <button
      onClick={() => setScreen(id)}
      aria-current={screen === id ? "page" : undefined}
      className={`rounded px-3 py-1.5 font-mono text-xs font-bold tracking-wider ${
        screen === id ? "bg-accent/15 text-accent" : "text-gray-400 hover:text-gray-200"
      }`}
    >
      {label}
    </button>
  );

  return (
    // "user" makes Framer Motion follow the system "reduce motion" setting
    <MotionConfig reducedMotion="user">
      <header className="border-b border-edge bg-panel/60">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <div className="flex items-center gap-2 font-mono font-bold tracking-widest text-accent">
            <ShieldCheck size={20} aria-hidden /> PHISHGUARD
          </div>
          <nav aria-label="Main" className="flex gap-1">
            {tab("upload", "ANALYZE")}
            {tab("samples", "SAMPLES")}
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-8">
        <AnimatePresence mode="wait">
          <motion.div
            key={screen}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.2 }}
          >
            {screen === "upload" && (
              <UploadScreen error={error} onFile={(f) => run(analyzeFile(f))} onText={(t) => run(analyzeText(t))} />
            )}
            {screen === "scanning" && <ScanningScreen />}
            {screen === "results" && report && <ResultsScreen report={report} onAgain={() => setScreen("upload")} />}
            {screen === "samples" && <SampleLibrary onRun={(id) => run(analyzeSample(id))} />}
          </motion.div>
        </AnimatePresence>
      </main>
    </MotionConfig>
  );
}
