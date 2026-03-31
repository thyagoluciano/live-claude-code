import BudgetBar from "./BudgetBar";
import PositionSlot from "./PositionSlot";

const BUDGET_TOTAL = 100;

/**
 * @param {{
 *   starters: object[],
 *   reserves: object[],
 *   captainId: number | null,
 *   budget: number,
 *   spent: number,
 *   onRemovePlayer: (id: number) => void,
 *   onSetCaptain: (id: number) => void,
 *   onConfirm: () => void,
 *   errors: string[]
 * }} props
 */
export default function TeamSelector({
  starters = [],
  reserves = [],
  captainId = null,
  budget = BUDGET_TOTAL,
  spent = 0,
  onRemovePlayer,
  onSetCaptain,
  onConfirm,
  errors = [],
}) {
  const byPosition = (pos) => starters.filter((p) => p.position === pos);

  // Build slots for each line
  const gkSlots = buildSlots("GK", byPosition("GK"), 1);
  const defSlots = buildSlots("DEF", byPosition("DEF"), 4);
  const midSlots = buildSlots("MID", byPosition("MID"), 3);
  const fwdSlots = buildSlots("FWD", byPosition("FWD"), 3);

  const hasErrors = errors.length > 0;

  return (
    <div className="flex flex-col gap-4">
      {/* Budget bar */}
      <BudgetBar total={budget} spent={spent} />

      {/* Field */}
      <div
        className="rounded-2xl border border-slate-700 p-4 md:p-6"
        style={{ background: "linear-gradient(180deg, #0d3320 0%, #0a2416 50%, #061a10 100%)" }}
      >
        <p className="text-center text-slate-400 text-xs uppercase tracking-widest mb-4">Campo</p>

        {/* FWD line */}
        <FieldLine label="Atacantes" slots={fwdSlots} captainId={captainId} onRemove={onRemovePlayer} onSetCaptain={onSetCaptain} />

        {/* MID line */}
        <FieldLine label="Meio-campo" slots={midSlots} captainId={captainId} onRemove={onRemovePlayer} onSetCaptain={onSetCaptain} />

        {/* DEF line */}
        <FieldLine label="Defensores" slots={defSlots} captainId={captainId} onRemove={onRemovePlayer} onSetCaptain={onSetCaptain} />

        {/* GK line */}
        <FieldLine label="Goleiro" slots={gkSlots} captainId={captainId} onRemove={onRemovePlayer} onSetCaptain={onSetCaptain} />
      </div>

      {/* Reserves */}
      {reserves.length > 0 && (
        <div className="bg-slate-800/50 rounded-xl border border-slate-700 p-4">
          <p className="text-slate-400 text-xs uppercase tracking-widest mb-3">Reservas</p>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            {reserves.map((player) => (
              <PositionSlot
                key={player.id}
                position={player.position}
                player={player}
                isCaptain={captainId === player.id}
                onRemove={onRemovePlayer}
                onSetCaptain={onSetCaptain}
              />
            ))}
          </div>
        </div>
      )}

      {/* Errors */}
      {hasErrors && (
        <div className="bg-red-900/30 border border-red-700 rounded-lg p-3">
          <p className="text-red-400 text-xs font-semibold mb-1">Corrija os erros:</p>
          <ul className="list-disc list-inside space-y-0.5">
            {errors.map((err, i) => (
              <li key={i} className="text-red-300 text-xs">
                {err}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Confirm button */}
      <button
        onClick={onConfirm}
        disabled={hasErrors}
        className={`
          w-full py-3 rounded-xl font-bold text-base transition-all
          ${hasErrors
            ? "bg-slate-700 text-slate-500 cursor-not-allowed"
            : "bg-primary hover:bg-green-500 text-white shadow-lg shadow-primary/30 hover:shadow-primary/50"
          }
        `}
      >
        Confirmar Time
      </button>
    </div>
  );
}

function buildSlots(position, players, total) {
  const slots = [...players];
  while (slots.length < total) slots.push(null);
  return slots.map((p, i) => ({ key: `${position}-${i}`, position, player: p }));
}

function FieldLine({ label, slots, captainId, onRemove, onSetCaptain }) {
  return (
    <div className="mb-4">
      <p className="text-center text-slate-500 text-xs mb-2">{label}</p>
      <div className={`grid gap-2 ${slots.length === 1 ? "grid-cols-1 max-w-[120px] mx-auto" : `grid-cols-${slots.length}`}`}>
        {slots.map(({ key, position, player }) => (
          <PositionSlot
            key={key}
            position={position}
            player={player}
            isCaptain={player ? captainId === player.id : false}
            onRemove={onRemove}
            onSetCaptain={onSetCaptain}
          />
        ))}
      </div>
    </div>
  );
}
