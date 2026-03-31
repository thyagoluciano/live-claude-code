import { useState } from "react";

/**
 * @param {{
 *   league: {
 *     id: number,
 *     name: string,
 *     code: string,
 *     members_count: number,
 *     my_position: number | null
 *   },
 *   onClick: () => void
 * }} props
 */
export default function LeagueCard({ league, onClick }) {
  const [copied, setCopied] = useState(false);

  function handleCopyCode(e) {
    e.stopPropagation();
    navigator.clipboard.writeText(league.code).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
  }

  return (
    <div
      onClick={onClick}
      className="bg-slate-800 border border-green-600/40 hover:border-green-600 rounded-xl p-5 cursor-pointer transition-all hover:bg-slate-800/80 hover:shadow-lg hover:shadow-green-900/20 flex flex-col gap-3"
    >
      {/* Nome da liga */}
      <h3 className="text-white font-bold text-lg leading-tight truncate">
        {league.name}
      </h3>

      {/* Código da liga */}
      <div className="flex items-center gap-2">
        <span className="font-mono text-sm bg-slate-900 border border-slate-700 text-primary px-2.5 py-1 rounded-md tracking-widest font-semibold">
          {league.code}
        </span>
        <button
          onClick={handleCopyCode}
          title="Copiar código"
          className={`text-xs px-2.5 py-1 rounded-md border transition-colors font-medium ${
            copied
              ? "bg-green-600/20 border-green-600 text-green-400"
              : "bg-slate-700 border-slate-600 text-slate-300 hover:bg-slate-600 hover:text-white"
          }`}
        >
          {copied ? "Copiado!" : "Copiar"}
        </button>
      </div>

      {/* Rodapé: membros e posição */}
      <div className="flex items-center justify-between pt-1 border-t border-slate-700/60">
        <span className="text-slate-400 text-sm">
          {league.members_count ?? 0} membros
        </span>
        <span className="text-sm font-semibold">
          {league.my_position ? (
            <span className="text-secondary">#{league.my_position} no ranking</span>
          ) : (
            <span className="text-slate-500">— sem pontuação</span>
          )}
        </span>
      </div>
    </div>
  );
}
