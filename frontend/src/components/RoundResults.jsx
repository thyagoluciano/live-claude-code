import Spinner from "./Spinner";

const STATUS_BADGE = {
  finished: { label: "Encerrada", classes: "bg-green-900/40 text-green-400 border-green-700" },
  open: { label: "Aberta", classes: "bg-blue-900/40 text-blue-400 border-blue-700" },
  upcoming: { label: "Em breve", classes: "bg-slate-700/40 text-slate-400 border-slate-600" },
  locked: { label: "Bloqueada", classes: "bg-yellow-900/40 text-yellow-400 border-yellow-700" },
};

/**
 * @param {{
 *   round?: { id: number, name: string, status: string, matches?: object[] },
 *   loading?: boolean
 * }} props
 */
export default function RoundResults({ round, loading = false }) {
  if (loading) {
    return (
      <div className="flex justify-center py-8">
        <Spinner />
      </div>
    );
  }

  if (!round) {
    return (
      <p className="text-center text-slate-400 py-6">Nenhuma rodada disponível.</p>
    );
  }

  const badge = STATUS_BADGE[round.status] || STATUS_BADGE.upcoming;
  const matches = round.matches || [];

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-slate-700 bg-slate-800/80">
        <h3 className="text-white font-semibold">{round.name || `Rodada ${round.id}`}</h3>
        <span className={`text-xs font-semibold px-2.5 py-1 rounded-full border ${badge.classes}`}>
          {badge.label}
        </span>
      </div>

      {/* Matches */}
      {matches.length === 0 ? (
        <p className="text-center text-slate-400 py-6 text-sm">Jogos não disponíveis ainda.</p>
      ) : (
        <div className="divide-y divide-slate-700/50">
          {matches.map((match, idx) => (
            <MatchRow key={match.id ?? idx} match={match} />
          ))}
        </div>
      )}
    </div>
  );
}

function MatchRow({ match }) {
  const events = match.events || [];
  const isFinished = match.status === "finished" || match.home_score !== undefined;

  return (
    <div className="px-4 py-3">
      {/* Scoreline */}
      <div className="flex items-center justify-center gap-4">
        <span className="text-white font-semibold text-sm text-right flex-1 truncate">{match.home_team}</span>

        {isFinished ? (
          <span className="text-secondary font-bold text-lg min-w-[60px] text-center">
            {match.home_score} x {match.away_score}
          </span>
        ) : (
          <span className="text-slate-400 font-bold text-base min-w-[60px] text-center">vs</span>
        )}

        <span className="text-white font-semibold text-sm text-left flex-1 truncate">{match.away_team}</span>
      </div>

      {/* Events */}
      {events.length > 0 && (
        <div className="mt-2 space-y-0.5">
          {events.map((evt, i) => (
            <EventRow key={i} event={evt} />
          ))}
        </div>
      )}
    </div>
  );
}

function EventRow({ event }) {
  const icon = getEventIcon(event.type);
  return (
    <div className="flex items-center gap-2 text-xs text-slate-400">
      <span>{icon}</span>
      <span className="text-white">{event.player_name}</span>
      {event.minute && <span>{event.minute}&apos;</span>}
      {event.type && <span className="text-slate-500 capitalize">{formatEventType(event.type)}</span>}
    </div>
  );
}

function getEventIcon(type) {
  const icons = {
    goal: "⚽",
    assist: "👟",
    yellow_card: "🟨",
    red_card: "🟥",
    own_goal: "😬",
    clean_sheet: "🧤",
  };
  return icons[type] || "•";
}

function formatEventType(type) {
  const labels = {
    goal: "Gol",
    assist: "Assistência",
    yellow_card: "Cartão amarelo",
    red_card: "Cartão vermelho",
    own_goal: "Gol contra",
    clean_sheet: "Clean sheet",
  };
  return labels[type] || type;
}
