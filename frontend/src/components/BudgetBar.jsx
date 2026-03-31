/**
 * @param {{ total: number, spent: number }} props
 */
export default function BudgetBar({ total = 100, spent = 0 }) {
  const remaining = total - spent;
  const percentage = Math.min(100, Math.max(0, (spent / total) * 100));

  const barColor =
    remaining < 5
      ? "bg-red-500"
      : remaining < 20
      ? "bg-yellow-400"
      : "bg-primary";

  const textColor =
    remaining < 5
      ? "text-red-400"
      : remaining < 20
      ? "text-yellow-400"
      : "text-green-400";

  return (
    <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
      <div className="flex items-center justify-between mb-2">
        <span className="text-slate-300 text-sm font-medium">Orçamento</span>
        <span className={`text-sm font-bold ${textColor}`}>
          R$ {remaining.toFixed(1)}M restante
        </span>
      </div>

      {/* Progress bar */}
      <div className="h-2.5 w-full rounded-full bg-slate-700 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-300 ${barColor}`}
          style={{ width: `${percentage}%` }}
        />
      </div>

      <div className="flex items-center justify-between mt-1.5">
        <span className="text-slate-400 text-xs">Gasto: R$ {spent.toFixed(1)}M</span>
        <span className="text-slate-400 text-xs">Total: R$ {total}M</span>
      </div>
    </div>
  );
}
