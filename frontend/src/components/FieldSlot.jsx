const POSITION_BORDER = {
  GK: "border-green-500",
  DEF: "border-blue-500",
  MID: "border-yellow-400",
  FWD: "border-red-500",
};

const POSITION_BG = {
  GK: "bg-green-500/20",
  DEF: "bg-blue-500/20",
  MID: "bg-yellow-400/20",
  FWD: "bg-red-500/20",
};

const POSITION_TEXT = {
  GK: "text-green-400",
  DEF: "text-blue-400",
  MID: "text-yellow-400",
  FWD: "text-red-400",
};

/**
 * @param {{
 *   slotId: string,
 *   position: string,
 *   player: object | null,
 *   isCaptain?: boolean,
 *   viewMode?: boolean,
 *   onClick: () => void,
 * }} props
 */
export default function FieldSlot({ slotId, position, player, isCaptain = false, viewMode = false, onClick }) {
  const borderClass = POSITION_BORDER[position] || POSITION_BORDER.GK;
  const bgClass = POSITION_BG[position] || POSITION_BG.GK;
  const textClass = POSITION_TEXT[position] || POSITION_TEXT.GK;

  if (!player) {
    return (
      <button
        onClick={onClick}
        title={`Adicionar ${position}`}
        className={`
          w-12 h-12 rounded-full border-2 border-dashed ${borderClass} ${bgClass}
          flex flex-col items-center justify-center gap-0.5
          hover:scale-110 hover:border-solid transition-transform duration-150
          ${viewMode ? "cursor-default pointer-events-none" : "cursor-pointer"}
        `}
      >
        <span className={`text-base font-bold ${textClass}`}>+</span>
        <span className={`text-[9px] font-bold ${textClass} leading-none`}>{position}</span>
      </button>
    );
  }

  const abbreviate = (name) => {
    const parts = name.split(" ");
    if (parts.length === 1) return name.substring(0, 9);
    // first name abbreviated + last name
    const first = parts[0].substring(0, 1) + ".";
    const last = parts[parts.length - 1];
    const full = `${first} ${last}`;
    return full.length > 11 ? last.substring(0, 9) : full;
  };

  return (
    <button
      onClick={onClick}
      title={player.name}
      className={`
        relative flex flex-col items-center gap-0.5 group
        ${viewMode ? "cursor-default" : "cursor-pointer"}
      `}
    >
      {/* Avatar circle */}
      <div className={`relative w-12 h-12 rounded-full border-2 ${isCaptain ? "border-yellow-400" : borderClass} overflow-hidden bg-slate-700 shadow-md`}>
        {player.photo_url ? (
          <img
            src={player.photo_url}
            alt={player.name}
            className="w-full h-full object-cover"
            onError={(e) => { e.target.onerror = null; e.target.src = ""; e.target.style.display = "none"; }}
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-white text-sm font-bold">
            {player.name.charAt(0)}
          </div>
        )}

        {/* Captain badge */}
        {isCaptain && (
          <div className="absolute bottom-0 right-0 bg-yellow-400 text-slate-900 text-[8px] font-black rounded-full w-4 h-4 flex items-center justify-center leading-none">
            C
          </div>
        )}

        {/* View mode: points badge */}
        {viewMode && player.total_points != null && (
          <div className={`absolute top-0 left-0 right-0 bottom-0 flex items-center justify-center bg-black/60 rounded-full`}>
            <span className={`text-xs font-black ${player.total_points < 0 ? "text-red-400" : "text-white"}`}>
              {player.total_points >= 0 ? "+" : ""}{player.total_points}
            </span>
          </div>
        )}
      </div>

      {/* Name */}
      <span className="text-[10px] font-semibold text-white text-center leading-tight max-w-[60px] truncate drop-shadow-[0_1px_2px_rgba(0,0,0,0.9)]">
        {abbreviate(player.name)}
      </span>
    </button>
  );
}
