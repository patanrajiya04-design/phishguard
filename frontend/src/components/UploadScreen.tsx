import { motion, useReducedMotion } from "framer-motion";
import { AlertTriangle, FileUp } from "lucide-react";
import { useRef, useState } from "react";
import { MAX_BYTES } from "../api";

interface Props {
  error: string;
  onFile: (file: File) => void;
  onText: (text: string) => void;
}

export default function UploadScreen({ error, onFile, onText }: Props) {
  const [dragging, setDragging] = useState(false);
  const [text, setText] = useState("");
  const [localError, setLocalError] = useState("");
  const input = useRef<HTMLInputElement>(null);
  const reduce = useReducedMotion();

  function pick(file: File | undefined) {
    if (!file) return;
    if (file.size > MAX_BYTES) return setLocalError("File is larger than 1 MB.");
    if (!file.name.toLowerCase().endsWith(".eml")) return setLocalError("Please choose an .eml file.");
    setLocalError("");
    onFile(file);
  }

  const shownError = localError || error;

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="font-mono text-2xl font-bold text-accent">Analyze an email</h1>
        <p className="mt-1 text-sm text-gray-400">
          Nothing is opened or fetched. Links and attachments are only read as text.
        </p>
      </div>

      {/* Drag and drop zone. It is a button, so keyboard users can press Enter or Space. */}
      <motion.div
        role="button"
        tabIndex={0}
        aria-label="Choose an .eml file or drop it here"
        onClick={() => input.current?.click()}
        onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && (e.preventDefault(), input.current?.click())}
        onDragOver={(e) => (e.preventDefault(), setDragging(true))}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          pick(e.dataTransfer.files[0]);
        }}
        animate={{
          boxShadow: dragging
            ? "0 0 0 1px #22D3EE, 0 0 32px 4px rgba(34,211,238,0.45)"
            : "0 0 0 1px #1f2a3d, 0 0 0 0 rgba(34,211,238,0)",
        }}
        transition={{ duration: reduce ? 0 : 0.25 }}
        className="flex cursor-pointer flex-col items-center gap-2 rounded-lg bg-panel px-6 py-12 text-center"
      >
        <FileUp className="text-accent" size={32} aria-hidden />
        <p className="font-mono text-sm">{dragging ? "Release to scan" : "Drop an .eml file here"}</p>
        <p className="text-xs text-gray-400">or click / press Enter to browse · max 1 MB</p>
        <input
          ref={input}
          type="file"
          accept=".eml,message/rfc822"
          className="hidden"
          tabIndex={-1}
          onChange={(e) => pick(e.target.files?.[0])}
        />
      </motion.div>

      <div className="flex items-center gap-3 text-xs text-gray-500" aria-hidden>
        <span className="h-px flex-1 bg-edge" /> OR PASTE RAW EMAIL <span className="h-px flex-1 bg-edge" />
      </div>

      <div className="space-y-3">
        <label htmlFor="raw" className="sr-only">Raw email text</label>
        <textarea
          id="raw"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={"From: someone@example.com\nSubject: ...\n\nPaste the full raw email, headers included."}
          rows={9}
          spellCheck={false}
          className="w-full rounded-lg border border-edge bg-panel p-3 font-mono text-xs text-gray-200 placeholder:text-gray-600"
        />
        <button
          onClick={() => text.trim() && (setLocalError(""), onText(text))}
          disabled={!text.trim()}
          className="rounded bg-accent px-4 py-2 font-mono text-sm font-bold text-bg transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-40"
        >
          ANALYZE TEXT
        </button>
      </div>

      {shownError && (
        <p role="alert" className="flex items-center gap-2 rounded border border-bad/50 bg-bad/10 p-3 text-sm text-bad">
          <AlertTriangle size={16} aria-hidden /> Error: {shownError}
        </p>
      )}
    </div>
  );
}
