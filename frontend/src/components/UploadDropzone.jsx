import { CheckCircle2, FileUp, Loader2, UploadCloud, XCircle } from 'lucide-react';
import { useRef, useState } from 'react';

export default function UploadDropzone({ onFile, progress, loading, success, error }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function handleDrop(event) {
    event.preventDefault();
    setDragging(false);
    const file = event.dataTransfer.files?.[0];
    if (file) onFile(file);
  }

  function handlePick(event) {
    const file = event.target.files?.[0];
    if (file) onFile(file);
  }

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-soft dark:border-slate-700 dark:bg-slate-900">
      <div
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        className={`flex min-h-72 flex-col items-center justify-center rounded-lg border-2 border-dashed px-6 py-10 text-center transition ${
          dragging
            ? 'border-mint bg-teal-50 dark:bg-teal-950/40'
            : 'border-slate-300 bg-slate-50 dark:border-slate-700 dark:bg-slate-950'
        }`}
      >
        {loading ? (
          <Loader2 className="h-12 w-12 animate-spin text-mint" />
        ) : success ? (
          <CheckCircle2 className="success-pop h-14 w-14 text-mint" />
        ) : error ? (
          <XCircle className="h-14 w-14 text-berry" />
        ) : (
          <UploadCloud className="h-14 w-14 text-coral" />
        )}

        <h2 className="mt-5 text-2xl font-semibold text-ink dark:text-white">Analyze HDFC PDF Statement</h2>
        <p className="mt-2 max-w-xl text-sm leading-6 text-slate-600 dark:text-slate-300">
          Drop a text-based or scanned HDFC statement. The analyzer extracts account data, validates balances,
          categorizes every transaction, and prepares Excel, CSV, and JSON exports.
        </p>

        <div className="mt-6 flex flex-wrap justify-center gap-3">
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            className="inline-flex items-center gap-2 rounded-md bg-ink px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700 dark:bg-mint dark:text-slate-950 dark:hover:bg-teal-300"
          >
            <FileUp className="h-4 w-4" />
            Select PDF
          </button>
          <input ref={inputRef} type="file" accept="application/pdf" className="hidden" onChange={handlePick} />
        </div>

        {progress > 0 && (
          <div className="mt-7 w-full max-w-md">
            <div className="mb-2 flex justify-between text-xs font-medium text-slate-500 dark:text-slate-300">
              <span>Upload progress</span>
              <span>{progress}%</span>
            </div>
            <div className="h-2 rounded-full bg-slate-200 dark:bg-slate-800">
              <div className="h-2 rounded-full bg-mint transition-all" style={{ width: `${progress}%` }} />
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
