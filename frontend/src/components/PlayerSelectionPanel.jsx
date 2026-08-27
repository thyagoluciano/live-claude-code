import { useState } from "react";
import PlayerCard from "./PlayerCard";

const POSITION_LABELS = {
  GK: "Goleiro",
  DEF: "Defensor",
  MID: "Meia",
  FWD: "Atacante",
};

/**
 * @param {{
 *   isOpen: boolean,
 *   position: string | null,
 *   players: object[],
 *   selectedPlayerIds: number[],
 *   onSelectPlayer: (player: object) => void,
 *   onClose: () => void,
 * }} props
 */
export default function PlayerSelectionPanel({ isOpen, position, players, selectedPlayerIds, onSelectPlayer, onClose }) {
  const [search, setSearch] = useState("");

  const filtered = players.filter((p) => {
    if (p.position !== position) return false;
    if (search && !p.name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  // Sort: available first, then alphabetical
  const sorted = [...filtered].sort((a, b) => {
    const aDisabled = selectedPlayerIds.includes(a.id);
    const bDisabled = selectedPlayerIds.includes(b.id);
    if (aDisabled !== bDisabled) return aDisabled ? 1 : -1;
    return a.name.localeCompare(b.name);
  });

  return (
    <>
      {/* Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40"
          onClick={onClose}
        />
      )}

      {/* Panel */}
      <div
        className={`
          fixed top-0 right-0 h-full w-full sm:w-[380px] bg-slate-800 z-50
          flex flex-col shadow-2xl shadow-black/50
          transition-transform duration-300 ease-in-out
          ${isOpen ? "translate-x-0" : "translate-x-full"}
        `}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-slate-700 flex-shrink-0">
          <h3 className="text-white font-bold text-lg">
            Selecionar {POSITION_LABELS[position] || position}
          </h3>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white transition-colors p-1 rounded-lg hover:bg-slate-700"
          >
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Search */}
        <div className="p-4 pb-2 flex-shrink-0">
          <input
            type="text"
            placeholder="Buscar por nome..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm placeholder-slate-400 focus:outline-none focus:border-green-500"
          />
        </div>

        {/* Player count */}
        <div className="px-4 pb-2 flex-shrink-0">
          <span className="text-slate-400 text-xs">{sorted.filter(p => !selectedPlayerIds.includes(p.id)).length} disponíveis</span>
        </div>

        {/* List */}
        <div className="flex-1 overflow-y-auto px-4 pb-4 flex flex-col gap-2">
          {sorted.length === 0 ? (
            <p className="text-slate-400 text-sm text-center mt-8">Nenhum jogador encontrado</p>
          ) : (
            sorted.map((player) => {
              const isAlreadySelected = selectedPlayerIds.includes(player.id);
              return (
                <div
                  key={player.id}
                  onClick={() => !isAlreadySelected && onSelectPlayer(player)}
                >
                  <PlayerCard
                    player={player}
                    isSelected={isAlreadySelected}
                    disabled={isAlreadySelected}
                    onToggle={isAlreadySelected ? undefined : () => onSelectPlayer(player)}
                  />
                </div>
              );
            })
          )}
        </div>
      </div>
    </>
  );
}
