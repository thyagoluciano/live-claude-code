const POSITION_COLORS = {
  GK: { border: "border-green-500", text: "text-green-500", bg: "bg-green-500/20" },
  DEF: { border: "border-blue-500", text: "text-blue-500", bg: "bg-blue-500/20" },
  MID: { border: "border-yellow-400", text: "text-yellow-400", bg: "bg-yellow-400/20" },
  FWD: { border: "border-red-500", text: "text-red-500", bg: "bg-red-500/20" },
};

/**
 * @param {{
 *   position: string,
 *   player?: object | null,
 *   isCaptain?: boolean,
 *   onRemove?: (id: number) => void,
 *   onSetCaptain?: (id: number) => void
 * }} props
 */
export default function PositionSlot({ position, player = null, isCaptain = false, onRemove, onSetCaptain }) {
  const colors = POSITION_COLORS[position] || POSITION_COLORS.GK;

  if (!player) {
    return (
      <div
        className={`
          flex flex-col items-center justify-center rounded-lg border-2 border-dashed
          ${colors.border} ${colors.bg} p-3 min-h-[80px] opacity-60
        `}
      >
        <span className={`text-xs font-bold ${colors.text}`}>{position}</span>
        <span className="text-slate-500 text-xs mt-0.5">Vazio</span>
      </div>
    );
  }

  return (
    <div
      className={`
        relative flex flex-col items-center rounded-lg border-2 p-2 min-h-[80px]
        ${isCaptain ? "border-yellow-400 bg-yellow-400/10" : `${colors.border} bg-slate-700/50`}
      `}
    >
      {/* Captain badge */}
      {isCaptain && (
        <span className="absolute -top-2 -right-2 bg-yellow-400 text-slate-900 text-xs font-bold rounded-full w-5 h-5 flex items-center justify-center">
          C
        </span>
      )}

      {/* Position badge */}
      <span className={`text-xs font-bold ${colors.text} mb-1`}>{position}</span>

      {/* Player name */}
      <p className="text-white text-xs font-semibold text-center leading-tight truncate w-full text-center">
        {player.name}
      </p>

      {/* Score if present */}
      {player.score !== undefined && (
        <p className="text-secondary text-xs font-bold mt-0.5">{player.score} pts</p>
      )}

      {/* Actions */}
      <div className="flex items-center gap-1 mt-1.5">
        {onSetCaptain && !isCaptain && (
          <button
            onClick={() => onSetCaptain(player.id)}
            title="Definir como capitão"
            className="w-5 h-5 rounded-full border border-yellow-400/60 text-yellow-400 text-xs font-bold hover:bg-yellow-400/20 transition-colors flex items-center justify-center"
          >
            C
          </button>
        )}
        {onRemove && (
          <button
            onClick={() => onRemove(player.id)}
            title="Remover jogador"
            className="w-5 h-5 rounded-full bg-red-600/20 text-red-400 text-xs font-bold hover:bg-red-600/40 transition-colors flex items-center justify-center"
          >
            ×
          </button>
        )}
      </div>
    </div>
  );
}
