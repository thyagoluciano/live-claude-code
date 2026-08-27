import { useState, useEffect, useCallback } from "react";
import {
  fetchPlayers,
  fetchCurrentRound,
  fetchMyCurrentTeam,
  createTeam,
} from "../services/api";
import FootballField from "../components/FootballField";
import FormationPicker from "../components/FormationPicker";
import PlayerSelectionPanel from "../components/PlayerSelectionPanel";
import BudgetBar from "../components/BudgetBar";
import Spinner from "../components/Spinner";
import ErrorMessage from "../components/ErrorMessage";
import { FORMATIONS, DEFAULT_FORMATION } from "../data/formations";

const BUDGET_TOTAL = 100;
const DEFAULT_USER_ID = 1;
const POSITION_LABELS = { GK: "Goleiro", DEF: "Defensor", MID: "Meia", FWD: "Atacante" };

export default function MyTeam() {
  // Round state
  const [round, setRound] = useState(null);
  const [roundLoading, setRoundLoading] = useState(true);

  // My team (view mode)
  const [myTeam, setMyTeam] = useState(null);
  const [myTeamLoading, setMyTeamLoading] = useState(false);

  // Available players (edit mode)
  const [allPlayers, setAllPlayers] = useState([]);
  const [playersLoading, setPlayersLoading] = useState(false);

  // Field state
  const [formation, setFormation] = useState(DEFAULT_FORMATION);
  const [slotAssignments, setSlotAssignments] = useState({}); // { slotId: playerObj | null }
  const [captainId, setCaptainId] = useState(null);

  // Reserves (outside field)
  const [reserves, setReserves] = useState([]); // max 4, one per position

  // Panel state
  const [panelOpen, setPanelOpen] = useState(false);
  const [activeSlotId, setActiveSlotId] = useState(null);
  const [activeSlotPosition, setActiveSlotPosition] = useState(null);

  // Context menu (captain/remove on filled slot)
  const [contextSlotId, setContextSlotId] = useState(null);

  // Formation warning
  const [formationWarning, setFormationWarning] = useState(null);

  // Confirm state
  const [confirmLoading, setConfirmLoading] = useState(false);
  const [confirmError, setConfirmError] = useState(null);
  const [confirmSuccess, setConfirmSuccess] = useState(false);
  const [pageError, setPageError] = useState(null);

  const isEditMode = round?.status === "open";

  // ---- Data loading ----

  async function loadRound() {
    setRoundLoading(true);
    setPageError(null);
    try {
      const data = await fetchCurrentRound();
      setRound(data);
    } catch (err) {
      setPageError(err.message);
    } finally {
      setRoundLoading(false);
    }
  }

  async function loadMyTeam() {
    setMyTeamLoading(true);
    try {
      const data = await fetchMyCurrentTeam(DEFAULT_USER_ID);
      setMyTeam(data);
    } catch {
      setMyTeam(null);
    } finally {
      setMyTeamLoading(false);
    }
  }

  async function loadPlayers() {
    setPlayersLoading(true);
    try {
      const data = await fetchPlayers();
      setAllPlayers(data.players ?? []);
    } catch (err) {
      setPageError(err.message);
    } finally {
      setPlayersLoading(false);
    }
  }

  useEffect(() => {
    loadRound();
  }, []);

  useEffect(() => {
    if (round) {
      if (round.status === "open") {
        loadPlayers();
      } else {
        loadMyTeam();
      }
    }
  }, [round]);

  // ---- Derived state ----

  const starters = Object.values(slotAssignments).filter(Boolean);
  const currentRequired = FORMATIONS[formation]?.required ?? FORMATIONS[DEFAULT_FORMATION].required;

  const spent = [...starters, ...reserves].reduce(
    (sum, p) => sum + (p.current_price ?? p.price ?? 0),
    0
  );

  const selectedPlayerIds = [...starters, ...reserves].map((p) => p.id);

  // ---- Validation ----

  const validate = useCallback(() => {
    const errors = [];

    if (starters.length < 11) {
      errors.push(`Selecione ${11 - starters.length} jogador(es) ainda.`);
    }

    Object.entries(currentRequired).forEach(([pos, req]) => {
      const count = starters.filter((p) => p.position === pos).length;
      if (count < req) {
        errors.push(`Faltam ${req - count} ${POSITION_LABELS[pos]}(es).`);
      }
    });

    if (spent > BUDGET_TOTAL) {
      errors.push(`Orçamento excedido em R$ ${(spent - BUDGET_TOTAL).toFixed(1)}M.`);
    }

    if (starters.length === 11 && !captainId) {
      errors.push("Escolha um capitão (clique em um jogador no campo).");
    }

    return errors;
  }, [starters, spent, captainId, currentRequired]);

  const errors = validate();

  // ---- Formation change ----

  function handleFormationChange(newFormation) {
    if (newFormation === formation) return;

    const newSlots = FORMATIONS[newFormation].slots;
    const newRequired = FORMATIONS[newFormation].required;

    // Group current starters by position
    const byPosition = { GK: [], DEF: [], MID: [], FWD: [] };
    Object.values(slotAssignments).forEach((player) => {
      if (player) byPosition[player.position]?.push(player);
    });

    // Allocate players to new slots
    const posCounters = { GK: 0, DEF: 0, MID: 0, FWD: 0 };
    const newAssignments = {};
    const removed = [];

    newSlots.forEach((slot) => {
      const pos = slot.position;
      const idx = posCounters[pos] ?? 0;
      const available = byPosition[pos] ?? [];
      if (idx < available.length) {
        newAssignments[slot.id] = available[idx];
        posCounters[pos] = idx + 1;
      } else {
        newAssignments[slot.id] = null;
      }
    });

    // Find players that didn't fit
    Object.entries(byPosition).forEach(([pos, players]) => {
      const slotsForPos = newRequired[pos] ?? 0;
      if (players.length > slotsForPos) {
        players.slice(slotsForPos).forEach((p) => removed.push(p));
      }
    });

    // Remove captain if they were removed
    if (captainId && removed.some((p) => p.id === captainId)) {
      setCaptainId(null);
    }

    setFormation(newFormation);
    setSlotAssignments(newAssignments);

    if (removed.length > 0) {
      setFormationWarning(
        `${removed.length} jogador(es) removido(s) por incompatibilidade: ${removed.map((p) => p.name).join(", ")}`
      );
      setTimeout(() => setFormationWarning(null), 6000);
    }
  }

  // ---- Slot click ----

  function handleSlotClick(slotId, position) {
    const player = slotAssignments[slotId];
    if (player) {
      // Toggle context menu
      setContextSlotId((prev) => (prev === slotId ? null : slotId));
    } else {
      setContextSlotId(null);
      setActiveSlotId(slotId);
      setActiveSlotPosition(position);
      setPanelOpen(true);
    }
  }

  function handleSelectPlayer(player) {
    setSlotAssignments((prev) => ({ ...prev, [activeSlotId]: player }));
    setPanelOpen(false);
    setActiveSlotId(null);
    setActiveSlotPosition(null);
  }

  function handleRemoveFromSlot(slotId) {
    const player = slotAssignments[slotId];
    if (player && captainId === player.id) setCaptainId(null);
    setSlotAssignments((prev) => ({ ...prev, [slotId]: null }));
    setContextSlotId(null);
  }

  function handleSetCaptainFromSlot(slotId) {
    const player = slotAssignments[slotId];
    if (player) setCaptainId(player.id);
    setContextSlotId(null);
  }

  // ---- Reserves ----

  function handleToggleReserve(player) {
    if (reserves.some((r) => r.id === player.id)) {
      setReserves((prev) => prev.filter((r) => r.id !== player.id));
    } else {
      const alreadyHasPosition = reserves.some((r) => r.position === player.position);
      if (!alreadyHasPosition && reserves.length < 4) {
        setReserves((prev) => [...prev, player]);
      }
    }
  }

  // ---- Confirm team ----

  async function handleConfirm() {
    if (errors.length > 0) return;
    setConfirmLoading(true);
    setConfirmError(null);
    setConfirmSuccess(false);
    try {
      const reservesObj = {};
      reserves.forEach((p) => { reservesObj[p.position] = p.id; });
      const payload = {
        name: `Meu Time — Rodada ${round?.id ?? ""}`,
        formation,
        starters: starters.map((p) => p.id),
        reserves: reservesObj,
        captain_id: captainId,
        round_id: round?.id,
      };
      await createTeam(DEFAULT_USER_ID, payload);
      setConfirmSuccess(true);
    } catch (err) {
      setConfirmError(err.message);
    } finally {
      setConfirmLoading(false);
    }
  }

  // ---- Render ----

  if (roundLoading) {
    return (
      <div className="flex flex-col items-center justify-center py-24 gap-4">
        <Spinner size="lg" />
        <p className="text-slate-400">Carregando rodada...</p>
      </div>
    );
  }

  if (pageError) {
    return <ErrorMessage message={pageError} onRetry={loadRound} />;
  }

  if (!round) {
    return (
      <div className="text-center py-16">
        <p className="text-slate-400 text-lg">Nenhuma rodada disponível no momento.</p>
      </div>
    );
  }

  // ---- View mode ----
  if (!isEditMode) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Meu Time</h1>
          <p className="text-slate-400 text-sm mt-1">
            Rodada <strong className="text-white">{round.name}</strong> — Escalação bloqueada
          </p>
        </div>

        {myTeamLoading ? (
          <div className="flex justify-center py-16">
            <Spinner size="lg" />
          </div>
        ) : myTeam ? (
          <ViewModeTeam team={myTeam} />
        ) : (
          <div className="text-center py-16 bg-slate-800 rounded-xl border border-slate-700">
            <p className="text-slate-400 text-lg mb-2">Você não tem um time nesta rodada.</p>
            <p className="text-slate-500 text-sm">Monte seu time quando a próxima rodada abrir.</p>
          </div>
        )}
      </div>
    );
  }

  // ---- Edit mode ----
  return (
    <div className="space-y-5" onClick={() => contextSlotId && setContextSlotId(null)}>
      <div>
        <h1 className="text-2xl font-bold text-white">Montar Time</h1>
        <p className="text-slate-400 text-sm mt-1">
          Rodada <strong className="text-white">{round.name}</strong> — Selecione 11 titulares
        </p>
      </div>

      {confirmSuccess && (
        <div className="bg-green-900/30 border border-green-700 rounded-lg p-4 text-green-400 font-semibold text-center">
          Time confirmado com sucesso!
        </div>
      )}

      {confirmError && <ErrorMessage message={confirmError} />}

      {/* Formation picker */}
      <FormationPicker formation={formation} onChange={handleFormationChange} />

      {/* Formation warning */}
      {formationWarning && (
        <div className="bg-yellow-900/30 border border-yellow-700 rounded-lg px-4 py-3 text-yellow-400 text-sm">
          {formationWarning}
        </div>
      )}

      {/* Field */}
      <div className="relative max-w-sm mx-auto w-full" onClick={(e) => e.stopPropagation()}>
        {playersLoading ? (
          <div className="flex justify-center py-24">
            <Spinner size="lg" />
          </div>
        ) : (
          <FootballField
            formation={formation}
            slotAssignments={slotAssignments}
            onSlotClick={handleSlotClick}
            captainId={captainId}
            viewMode={false}
          />
        )}

        {/* Context menu for filled slots */}
        {contextSlotId && slotAssignments[contextSlotId] && (() => {
          const slot = FORMATIONS[formation].slots.find((s) => s.id === contextSlotId);
          if (!slot) return null;
          const player = slotAssignments[contextSlotId];
          const isCap = captainId === player.id;
          return (
            <div
              className="absolute z-30 bg-slate-800 border border-slate-600 rounded-xl shadow-2xl p-2 flex flex-col gap-1 min-w-[140px]"
              style={{
                left: `calc(${slot.x}% + 28px)`,
                top: `calc(${slot.y}% - 20px)`,
              }}
              onClick={(e) => e.stopPropagation()}
            >
              <p className="text-white text-xs font-semibold px-2 py-1 truncate max-w-[140px]">{player.name}</p>
              <hr className="border-slate-600" />
              {!isCap && (
                <button
                  className="text-left px-2 py-1.5 text-yellow-400 text-xs hover:bg-slate-700 rounded-lg transition-colors"
                  onClick={() => handleSetCaptainFromSlot(contextSlotId)}
                >
                  Tornar Capitão
                </button>
              )}
              {isCap && (
                <p className="px-2 py-1.5 text-yellow-400 text-xs opacity-60">Capitão ★</p>
              )}
              <button
                className="text-left px-2 py-1.5 text-red-400 text-xs hover:bg-slate-700 rounded-lg transition-colors"
                onClick={() => handleRemoveFromSlot(contextSlotId)}
              >
                Remover
              </button>
            </div>
          );
        })()}
      </div>

      {/* Budget */}
      <BudgetBar total={BUDGET_TOTAL} spent={spent} />

      {/* Progress summary */}
      <div className="grid grid-cols-4 gap-2 text-center">
        {["GK", "DEF", "MID", "FWD"].map((pos) => {
          const count = starters.filter((p) => p.position === pos).length;
          const req = currentRequired[pos] ?? 0;
          const done = count === req;
          return (
            <div key={pos} className={`rounded-lg py-2 px-1 ${done ? "bg-green-900/30 border border-green-700/40" : "bg-slate-800 border border-slate-700"}`}>
              <p className={`text-xs font-bold ${done ? "text-green-400" : "text-slate-400"}`}>{pos}</p>
              <p className={`text-sm font-black ${done ? "text-green-400" : "text-white"}`}>{count}/{req}</p>
            </div>
          );
        })}
      </div>

      {/* Reserves section */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
        <h3 className="text-slate-300 text-sm font-semibold mb-3">
          Reservas <span className="text-slate-500 font-normal">({reserves.length}/4 — 1 por posição)</span>
        </h3>
        {reserves.length === 0 ? (
          <p className="text-slate-500 text-xs">Adicione reservas pelo painel de jogadores</p>
        ) : (
          <div className="flex gap-2 flex-wrap">
            {reserves.map((p) => (
              <div key={p.id} className="flex items-center gap-1.5 bg-slate-700 rounded-lg px-3 py-1.5">
                <span className="text-white text-xs font-medium">{p.name}</span>
                <span className="text-slate-400 text-xs">({p.position})</span>
                <button
                  onClick={() => handleToggleReserve(p)}
                  className="text-red-400 hover:text-red-300 ml-1 text-xs"
                >✕</button>
              </div>
            ))}
          </div>
        )}
        {/* Quick add reserve button */}
        {reserves.length < 4 && (
          <button
            className="mt-2 text-xs text-slate-400 hover:text-white transition-colors underline underline-offset-2"
            onClick={() => {
              // Find position without a reserve
              const positions = ["GK", "DEF", "MID", "FWD"];
              const missingPos = positions.find((pos) => !reserves.some((r) => r.position === pos));
              if (missingPos) {
                setActiveSlotId("RESERVE");
                setActiveSlotPosition(missingPos);
                setPanelOpen(true);
              }
            }}
          >
            + Adicionar reserva
          </button>
        )}
      </div>

      {/* Errors */}
      {errors.length > 0 && (
        <ul className="space-y-1">
          {errors.map((e) => (
            <li key={e} className="text-red-400 text-xs flex items-center gap-1.5">
              <span>•</span> {e}
            </li>
          ))}
        </ul>
      )}

      {/* Confirm button */}
      <button
        onClick={handleConfirm}
        disabled={errors.length > 0 || confirmLoading}
        className={`
          w-full py-4 rounded-xl font-bold text-base transition-all duration-200
          ${errors.length === 0 && !confirmLoading
            ? "bg-green-600 hover:bg-green-500 text-white shadow-lg shadow-green-600/30 cursor-pointer"
            : "bg-slate-700 text-slate-500 cursor-not-allowed"
          }
        `}
      >
        {confirmLoading ? "Confirmando..." : "Confirmar Time"}
      </button>

      {/* Player selection panel */}
      <PlayerSelectionPanel
        isOpen={panelOpen}
        position={activeSlotPosition}
        players={allPlayers}
        selectedPlayerIds={selectedPlayerIds}
        onSelectPlayer={(player) => {
          if (activeSlotId === "RESERVE") {
            handleToggleReserve(player);
            setPanelOpen(false);
            setActiveSlotId(null);
            setActiveSlotPosition(null);
          } else {
            handleSelectPlayer(player);
          }
        }}
        onClose={() => {
          setPanelOpen(false);
          setActiveSlotId(null);
          setActiveSlotPosition(null);
        }}
      />
    </div>
  );
}

function ViewModeTeam({ team }) {
  const formationKey = team.formation || DEFAULT_FORMATION;
  const formation = FORMATIONS[formationKey] || FORMATIONS[DEFAULT_FORMATION];

  // Reconstruct slotAssignments from team.players
  const slotAssignments = {};
  const byPosition = { GK: [], DEF: [], MID: [], FWD: [] };
  (team.players || []).forEach((p) => {
    if (p.is_starter) byPosition[p.position]?.push(p);
  });

  const posCounters = { GK: 0, DEF: 0, MID: 0, FWD: 0 };
  formation.slots.forEach((slot) => {
    const pos = slot.position;
    const idx = posCounters[pos] ?? 0;
    const available = byPosition[pos] ?? [];
    slotAssignments[slot.id] = available[idx] || null;
    posCounters[pos] = idx + 1;
  });

  return (
    <div className="space-y-4">
      {/* Team name & score */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-5 flex items-center justify-between">
        <div>
          <p className="text-slate-400 text-xs mb-1">Time</p>
          <h2 className="text-white font-bold text-xl">{team.name || "Meu Time"}</h2>
          <p className="text-slate-400 text-xs mt-1">Formação: {formationKey}</p>
        </div>
        {team.total_points !== undefined && (
          <div className="text-right">
            <p className="text-slate-400 text-xs mb-1">Pontuação</p>
            <p className="text-yellow-400 font-bold text-3xl">{team.total_points ?? "—"}</p>
            <p className="text-slate-400 text-xs">pontos</p>
          </div>
        )}
      </div>

      {/* Field */}
      <div className="max-w-sm mx-auto w-full">
        <FootballField
          formation={formationKey}
          slotAssignments={slotAssignments}
          onSlotClick={() => {}}
          captainId={team.captain_id}
          viewMode={true}
        />
      </div>
    </div>
  );
}
