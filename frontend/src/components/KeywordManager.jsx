import { Plus, Trash2 } from 'lucide-react';
import { useState } from 'react';

const initialRules = {
  Salary: ['salary', 'payroll', 'bonus'],
  EMI: ['emi', 'nach', 'ecs'],
  UPI: ['upi', 'gpay', 'phonepe', 'paytm'],
  Shopping: ['amazon', 'flipkart', 'myntra'],
  Travel: ['uber', 'ola', 'irctc'],
};

export default function KeywordManager() {
  const [rules, setRules] = useState(() => JSON.parse(localStorage.getItem('keywordRules') || 'null') || initialRules);
  const [category, setCategory] = useState('Salary');
  const [keyword, setKeyword] = useState('');

  function persist(nextRules) {
    setRules(nextRules);
    localStorage.setItem('keywordRules', JSON.stringify(nextRules));
  }

  function addKeyword() {
    const trimmed = keyword.trim();
    if (!trimmed) return;
    const nextRules = { ...rules, [category]: [...new Set([...(rules[category] || []), trimmed])] };
    persist(nextRules);
    setKeyword('');
  }

  function removeKeyword(group, value) {
    persist({ ...rules, [group]: rules[group].filter((item) => item !== value) });
  }

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h3 className="text-base font-semibold text-ink dark:text-white">Keyword Management</h3>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Local draft rules for category planning.</p>
        </div>
        <div className="flex flex-col gap-2 sm:flex-row">
          <select value={category} onChange={(event) => setCategory(event.target.value)} className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950">
            {Object.keys(rules).map((key) => <option key={key}>{key}</option>)}
          </select>
          <input value={keyword} onChange={(event) => setKeyword(event.target.value)} placeholder="Add keyword" className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950" />
          <button onClick={addKeyword} className="inline-flex items-center justify-center gap-2 rounded-md bg-mint px-3 py-2 text-sm font-semibold text-slate-950">
            <Plus className="h-4 w-4" />
            Add
          </button>
        </div>
      </div>
      <div className="mt-4 grid gap-3 md:grid-cols-2 xl:grid-cols-3">
        {Object.entries(rules).map(([group, keywords]) => (
          <div key={group} className="rounded-lg border border-slate-200 p-3 dark:border-slate-700">
            <p className="font-semibold text-ink dark:text-white">{group}</p>
            <div className="mt-3 flex flex-wrap gap-2">
              {keywords.map((item) => (
                <span key={item} className="inline-flex items-center gap-1 rounded-md bg-slate-100 px-2 py-1 text-xs dark:bg-slate-800">
                  {item}
                  <button onClick={() => removeKeyword(group, item)} aria-label={`Remove ${item}`}>
                    <Trash2 className="h-3 w-3" />
                  </button>
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
