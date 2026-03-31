const POSITION_COLORS = {
  GK: "border-green-500 text-green-500 bg-green-500/10",
  DEF: "border-blue-500 text-blue-500 bg-blue-500/10",
  MID: "border-yellow-400 text-yellow-400 bg-yellow-400/10",
  FWD: "border-red-500 text-red-500 bg-red-500/10",
};

const POSITION_BORDER = {
  GK: "border-green-500",
  DEF: "border-blue-500",
  MID: "border-yellow-400",
  FWD: "border-red-500",
};

const COUNTRY_FLAGS = {
  Brasil: "🇧🇷",
  Brazil: "🇧🇷",
  Argentina: "🇦🇷",
  France: "🇫🇷",
  França: "🇫🇷",
  Germany: "🇩🇪",
  Alemanha: "🇩🇪",
  England: "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
  Inglaterra: "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
  Spain: "🇪🇸",
  Espanha: "🇪🇸",
  Portugal: "🇵🇹",
  Netherlands: "🇳🇱",
  Holanda: "🇳🇱",
  Italy: "🇮🇹",
  Itália: "🇮🇹",
  Croatia: "🇭🇷",
  Croácia: "🇭🇷",
  Morocco: "🇲🇦",
  Marrocos: "🇲🇦",
  Japan: "🇯🇵",
  Japão: "🇯🇵",
  Mexico: "🇲🇽",
  México: "🇲🇽",
  USA: "🇺🇸",
  "United States": "🇺🇸",
  Serbia: "🇷🇸",
  Sérvia: "🇷🇸",
  Senegal: "🇸🇳",
  Uruguay: "🇺🇾",
  Uruguai: "🇺🇾",
};

function getFlag(country) {
  return COUNTRY_FLAGS[country] || "🏳️";
}

/**
 * @param {{
 *   player: { id: number, name: string, position: string, country: string, current_price: number, photo_url?: string },
 *   isSelected?: boolean,
 *   isCaptain?: boolean,
 *   onToggle?: (player: object) => void,
 *   onSetCaptain?: (id: number) => void,
 *   disabled?: boolean
 * }} props
 */
export default function PlayerCard({
  player,
  isSelected = false,
  isCaptain = false,
  onToggle,
  onSetCaptain,
  disabled = false,
}) {
  const pos = player.position || "GK";
  const positionClasses = POSITION_COLORS[pos] || POSITION_COLORS.GK;
  const borderClass = POSITION_BORDER[pos] || POSITION_BORDER.GK;

  return (
    <div
      className={`
        relative bg-slate-800 rounded-xl border-2 p-4 flex flex-col gap-3 transition-all duration-200
        ${isCaptain ? "border-yellow-400 shadow-lg shadow-yellow-400/20" : isSelected ? `${borderClass} shadow-md` : "border-slate-700"}
        ${disabled ? "opacity-50 pointer-events-none" : "hover:border-slate-500"}
      `}
    >
      {/* Captain badge */}
      {isCaptain && (
        <div className="absolute top-2 right-2 bg-yellow-400 text-slate-900 text-xs font-bold rounded-full w-6 h-6 flex items-center justify-center shadow">
          C
        </div>
      )}

      {/* Position badge */}
      <div className="flex items-start gap-3">
        {/* Avatar */}
        <div className="flex-shrink-0">
          {player.photo_url ? (
            <img
              src={player.photo_url}
              alt={player.name}
              className="w-12 h-12 rounded-full object-cover bg-slate-700"
              onError={(e) => { e.target.onerror = null; e.target.src = ""; }}
            />
          ) : (
            <div className="w-12 h-12 rounded-full bg-slate-700 flex items-center justify-center text-slate-400 text-xl">
              👤
            </div>
          )}
        </div>

        {/* Info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-1.5 mb-0.5">
            <span className={`text-xs font-bold px-1.5 py-0.5 rounded border ${positionClasses}`}>
              {pos}
            </span>
          </div>
          <p className="text-white font-semibold text-sm truncate leading-tight">{player.name}</p>
          <p className="text-slate-400 text-xs mt-0.5">
            {getFlag(player.country)} {player.country}
          </p>
        </div>
      </div>

      {/* Price */}
      <div className="flex items-center justify-between">
        <div className="flex flex-col gap-0.5">
          <span className="text-secondary font-bold text-base">
            R$ {(player.current_price ?? player.price ?? 0).toFixed(1)}M
          </span>
          {player.current_price != null && player.base_price != null && player.current_price !== player.base_price && (
            <span className={`text-xs font-medium ${player.current_price > player.base_price ? "text-green-400" : "text-red-400"}`}>
              {player.current_price > player.base_price ? "▲" : "▼"}{" "}
              {Math.abs(player.current_price - player.base_price).toFixed(1)}M
            </span>
          )}
        </div>

        <div className="flex items-center gap-1.5">
          {/* Captain button — only when selected and onSetCaptain provided */}
          {isSelected && onSetCaptain && !isCaptain && (
            <button
              onClick={() => onSetCaptain(player.id)}
              title="Definir como capitão"
              className="w-7 h-7 rounded-full border border-yellow-400/60 text-yellow-400 text-xs font-bold hover:bg-yellow-400/20 transition-colors"
            >
              C
            </button>
          )}

          {/* Add / Remove button */}
          {onToggle && (
            <button
              onClick={() => onToggle(player)}
              className={`
                px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors
                ${isSelected
                  ? "bg-red-600/20 text-red-400 border border-red-600/40 hover:bg-red-600/30"
                  : "bg-primary/20 text-primary border border-primary/40 hover:bg-primary/30"
                }
              `}
            >
              {isSelected ? "Remover" : "Adicionar"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
