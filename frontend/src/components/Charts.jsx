import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

const COLORS = ['#14b8a6', '#f97316', '#be123c', '#2563eb', '#7c3aed', '#16a34a', '#ca8a04', '#0891b2'];

export default function Charts({ analytics }) {
  if (!analytics) return null;
  const categoryData = analytics.category_summary.map((item) => ({
    name: item.category,
    value: Number(item.credit) + Number(item.debit),
  }));
  const monthlyData = analytics.monthly_summary.map((item) => ({
    month: item.month,
    credits: Number(item.credit),
    debits: Number(item.debit),
  }));

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h3 className="text-base font-semibold text-ink dark:text-white">Category Mix</h3>
        <div className="mt-4 h-72">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={categoryData} dataKey="value" nameKey="name" innerRadius={54} outerRadius={94} paddingAngle={2}>
                {categoryData.map((entry, index) => (
                  <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h3 className="text-base font-semibold text-ink dark:text-white">Monthly Flow</h3>
        <div className="mt-4 h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={monthlyData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="credits" fill="#14b8a6" />
              <Bar dataKey="debits" fill="#f97316" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
