import { BadgeIndianRupee, Files, PieChart, ShieldCheck } from 'lucide-react';

const formatter = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });

export default function SummaryCards({ data }) {
  if (!data) return null;
  const cards = [
    { label: 'Total Credits', value: formatter.format(Number(data.analytics.total_credits)), icon: BadgeIndianRupee },
    { label: 'Total Debits', value: formatter.format(Number(data.analytics.total_debits)), icon: BadgeIndianRupee },
    { label: 'Transactions', value: data.analytics.transaction_count, icon: Files },
    { label: 'Categorized', value: `${data.analytics.percentage_categorized}%`, icon: PieChart },
    { label: 'PDF Type', value: data.pdf_type, icon: ShieldCheck },
  ];

  return (
    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
      {cards.map(({ label, value, icon: Icon }) => (
        <div key={label} className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <div className="flex items-center justify-between gap-2">
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">{label}</p>
            <Icon className="h-4 w-4 text-coral" />
          </div>
          <p className="mt-3 break-words text-xl font-bold text-ink dark:text-white">{value}</p>
        </div>
      ))}
    </div>
  );
}
