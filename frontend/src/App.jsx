import { Download, Moon, Server, Sun } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { api, downloadReport, uploadStatement } from './api/client';
import Charts from './components/Charts';
import KeywordManager from './components/KeywordManager';
import SummaryCards from './components/SummaryCards';
import TransactionsTable from './components/TransactionsTable';
import UploadDropzone from './components/UploadDropzone';

export default function App() {
  const [dark, setDark] = useState(() => localStorage.getItem('theme') === 'dark');
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [health, setHealth] = useState('checking');

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark);
    localStorage.setItem('theme', dark ? 'dark' : 'light');
  }, [dark]);

  useEffect(() => {
    api.get('/health').then(() => setHealth('online')).catch(() => setHealth('offline'));
  }, []);

  const warnings = useMemo(() => result?.warnings || [], [result]);

  async function handleFile(file) {
    setError('');
    setResult(null);
    setProgress(0);
    setLoading(true);
    try {
      const response = await uploadStatement(file, (event) => {
        if (event.total) setProgress(Math.round((event.loaded * 100) / event.total));
      });
      setResult(response.data);
      setProgress(100);
    } catch (requestError) {
      setError(requestError.response?.data?.detail || 'Unable to analyze this PDF.');
    } finally {
      setLoading(false);
    }
  }

  async function handleDownload(format) {
    const response = await downloadReport(format);
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.download = `bank-statement-report.${format}`;
    link.click();
    window.URL.revokeObjectURL(url);
  }

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <header className="border-b border-slate-200 bg-white/90 backdrop-blur dark:border-slate-800 dark:bg-slate-950/90">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-coral">Production Analyzer</p>
            <h1 className="mt-1 text-3xl font-bold text-ink dark:text-white">Bank Statement Analyzer</h1>
          </div>
          <div className="flex items-center gap-2">
            <span className={`inline-flex items-center gap-2 rounded-md px-3 py-2 text-sm ${health === 'online' ? 'bg-teal-100 text-teal-800 dark:bg-teal-950 dark:text-teal-200' : 'bg-orange-100 text-orange-800 dark:bg-orange-950 dark:text-orange-200'}`}>
              <Server className="h-4 w-4" />
              API {health}
            </span>
            <button
              type="button"
              onClick={() => setDark((value) => !value)}
              className="inline-flex h-10 w-10 items-center justify-center rounded-md border border-slate-300 bg-white dark:border-slate-700 dark:bg-slate-900"
              aria-label="Toggle dark mode"
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6">
        <UploadDropzone onFile={handleFile} progress={progress} loading={loading} success={Boolean(result)} error={error} />

        {error && (
          <div className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800 dark:border-rose-900 dark:bg-rose-950 dark:text-rose-100">
            {error}
          </div>
        )}

        {result && (
          <>
            <section className="grid gap-4 rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900 lg:grid-cols-3">
              {Object.entries(result.account_details).map(([key, value]) => (
                <div key={key}>
                  <p className="text-xs font-semibold uppercase text-slate-500">{key.replaceAll('_', ' ')}</p>
                  <p className="mt-1 break-words font-medium text-ink dark:text-white">{value || 'Unavailable'}</p>
                </div>
              ))}
              {result.ocr_confidence_score && (
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">OCR confidence</p>
                  <p className="mt-1 font-medium text-ink dark:text-white">{result.ocr_confidence_score}%</p>
                </div>
              )}
            </section>

            {warnings.length > 0 && (
              <section className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900 dark:border-amber-900 dark:bg-amber-950 dark:text-amber-100">
                <p className="font-semibold">Validation warnings</p>
                <ul className="mt-2 grid gap-1">
                  {warnings.map((warning, index) => (
                    <li key={`${warning.row}-${index}`}>Row {warning.row || '-'}: {warning.message}</li>
                  ))}
                </ul>
              </section>
            )}

            <SummaryCards data={result} />

            <div className="flex flex-wrap gap-2">
              {['xlsx', 'csv', 'json'].map((format) => (
                <button
                  key={format}
                  onClick={() => handleDownload(format)}
                  className="inline-flex items-center gap-2 rounded-md bg-ink px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700 dark:bg-mint dark:text-slate-950"
                >
                  <Download className="h-4 w-4" />
                  Download {format.toUpperCase()}
                </button>
              ))}
            </div>

            <Charts analytics={result.analytics} />
            <TransactionsTable transactions={result.transactions} />
          </>
        )}

        <KeywordManager />
      </div>
    </main>
  );
}
