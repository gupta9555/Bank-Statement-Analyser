import { ArrowDownUp, Search } from 'lucide-react';
import { useMemo, useState } from 'react';

const pageSizes = [10, 25, 50, 100];

export default function TransactionsTable({ transactions }) {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('All');
  const [sortKey, setSortKey] = useState('date');
  const [sortDirection, setSortDirection] = useState('asc');
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);

  const categories = useMemo(() => ['All', ...new Set((transactions || []).map((item) => item.category))], [transactions]);
  const filtered = useMemo(() => {
    const lowered = query.toLowerCase();
    return (transactions || [])
      .filter((item) => category === 'All' || item.category === category)
      .filter((item) => `${item.description} ${item.reference_number || ''}`.toLowerCase().includes(lowered))
      .sort((a, b) => {
        const left = a[sortKey] ?? '';
        const right = b[sortKey] ?? '';
        const result = Number(left) || Number(right) ? Number(left) - Number(right) : String(left).localeCompare(String(right));
        return sortDirection === 'asc' ? result : -result;
      });
  }, [transactions, query, category, sortKey, sortDirection]);

  const pageCount = Math.max(1, Math.ceil(filtered.length / pageSize));
  const pageRows = filtered.slice((page - 1) * pageSize, page * pageSize);

  function toggleSort(key) {
    setSortKey(key);
    setSortDirection((current) => (sortKey === key && current === 'asc' ? 'desc' : 'asc'));
  }

  if (!transactions?.length) return null;

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
        <h3 className="text-base font-semibold text-ink dark:text-white">Complete Ledger</h3>
        <div className="flex flex-col gap-2 sm:flex-row">
          <label className="relative">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              value={query}
              onChange={(event) => {
                setQuery(event.target.value);
                setPage(1);
              }}
              placeholder="Search transactions"
              className="w-full rounded-md border border-slate-300 bg-white py-2 pl-9 pr-3 text-sm dark:border-slate-700 dark:bg-slate-950"
            />
          </label>
          <select
            value={category}
            onChange={(event) => {
              setCategory(event.target.value);
              setPage(1);
            }}
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950"
          >
            {categories.map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
          <select
            value={pageSize}
            onChange={(event) => {
              setPageSize(Number(event.target.value));
              setPage(1);
            }}
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950"
          >
            {pageSizes.map((size) => (
              <option key={size} value={size}>{size} rows</option>
            ))}
          </select>
        </div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="min-w-full divide-y divide-slate-200 text-sm dark:divide-slate-800">
          <thead>
            <tr className="text-left text-xs uppercase text-slate-500">
              {['date', 'value_date', 'description', 'credit', 'debit', 'running_balance', 'category'].map((key) => (
                <th key={key} className="whitespace-nowrap px-3 py-3 font-semibold">
                  <button type="button" onClick={() => toggleSort(key)} className="inline-flex items-center gap-1">
                    {key.replace('_', ' ')}
                    <ArrowDownUp className="h-3 w-3" />
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
            {pageRows.map((item, index) => (
              <tr key={`${item.date}-${item.reference_number}-${index}`} className={!item.balance_valid ? 'bg-rose-50 dark:bg-rose-950/30' : ''}>
                <td className="whitespace-nowrap px-3 py-3">{item.date}</td>
                <td className="whitespace-nowrap px-3 py-3">{item.value_date}</td>
                <td className="min-w-80 px-3 py-3">{item.description}</td>
                <td className="whitespace-nowrap px-3 py-3 text-teal-600">{item.credit}</td>
                <td className="whitespace-nowrap px-3 py-3 text-orange-600">{item.debit}</td>
                <td className="whitespace-nowrap px-3 py-3">{item.running_balance}</td>
                <td className="whitespace-nowrap px-3 py-3">{item.category}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-4 flex flex-col gap-2 text-sm text-slate-600 dark:text-slate-300 sm:flex-row sm:items-center sm:justify-between">
        <span>Showing {pageRows.length} of {filtered.length} transactions</span>
        <div className="flex items-center gap-2">
          <button className="rounded-md border px-3 py-1 disabled:opacity-40" disabled={page === 1} onClick={() => setPage((value) => value - 1)}>Prev</button>
          <span>Page {page} / {pageCount}</span>
          <button className="rounded-md border px-3 py-1 disabled:opacity-40" disabled={page === pageCount} onClick={() => setPage((value) => value + 1)}>Next</button>
        </div>
      </div>
    </section>
  );
}
