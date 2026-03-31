import Spinner from "./Spinner";

/**
 * @param {{
 *   ranking: Array<{ position: number, team_name: string, user_name?: string, total_points: number, variation?: number }>,
 *   currentUserId?: number,
 *   isLeague?: boolean,
 *   loading?: boolean
 * }} props
 */
export default function RankingTable({ ranking = [], currentUserId, isLeague = false, loading = false }) {
  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!ranking.length) {
    return (
      <p className="text-center text-slate-400 py-8">Nenhum dado de ranking disponível.</p>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-700">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-slate-800 border-b border-slate-700">
            <th className="px-4 py-3 text-left text-slate-400 font-semibold w-12">#</th>
            <th className="px-4 py-3 text-left text-slate-400 font-semibold">
              {isLeague ? "Participante" : "Time / Jogador"}
            </th>
            <th className="px-4 py-3 text-right text-slate-400 font-semibold">Pontos</th>
            <th className="px-4 py-3 text-right text-slate-400 font-semibold hidden sm:table-cell">Variação</th>
          </tr>
        </thead>
        <tbody>
          {ranking.map((entry, idx) => {
            const isCurrentUser = currentUserId && entry.user_id === currentUserId;
            const variation = entry.variation ?? 0;

            return (
              <tr
                key={entry.team_id ?? entry.user_id ?? idx}
                className={`
                  border-b border-slate-700/50 transition-colors
                  ${isCurrentUser ? "bg-green-900/30 border-l-2 border-l-primary" : "hover:bg-slate-800/50"}
                `}
              >
                {/* Position */}
                <td className="px-4 py-3 font-bold">
                  {entry.position <= 3 ? (
                    <span className={getMedalClass(entry.position)}>{getMedal(entry.position)}</span>
                  ) : (
                    <span className="text-slate-400">{entry.position}</span>
                  )}
                </td>

                {/* Name */}
                <td className="px-4 py-3">
                  <div>
                    <p className={`font-semibold ${isCurrentUser ? "text-primary" : "text-white"}`}>
                      {entry.team_name || "—"}
                      {isCurrentUser && (
                        <span className="ml-2 text-xs bg-primary/20 text-primary px-1.5 py-0.5 rounded-full">
                          Você
                        </span>
                      )}
                    </p>
                    {entry.user_name && (
                      <p className="text-slate-400 text-xs">{entry.user_name}</p>
                    )}
                  </div>
                </td>

                {/* Points */}
                <td className="px-4 py-3 text-right">
                  <span className="text-secondary font-bold text-base">{entry.total_points ?? 0}</span>
                </td>

                {/* Variation */}
                <td className="px-4 py-3 text-right hidden sm:table-cell">
                  {variation > 0 ? (
                    <span className="text-green-400 font-semibold">▲ {variation}</span>
                  ) : variation < 0 ? (
                    <span className="text-red-400 font-semibold">▼ {Math.abs(variation)}</span>
                  ) : (
                    <span className="text-slate-500">—</span>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function getMedal(position) {
  return ["🥇", "🥈", "🥉"][position - 1] || position;
}

function getMedalClass(position) {
  const classes = ["text-yellow-400", "text-slate-300", "text-amber-600"];
  return `text-lg ${classes[position - 1] || ""}`;
}
