import { useState, useEffect, useCallback } from "react";
import {
  fetchPlayers,
  fetchCurrentRound,
  fetchMyCurrentTeam,
  createTeam,
} from "../services/api";
import TeamSelector from "../components/TeamSelector";
import PlayerCard from "../components/PlayerCard";
import BudgetBar from "../components/BudgetBar";
import Spinner from "../components/Spinner";
import ErrorMessage from "../components/ErrorMessage";

const BUDGET_TOTAL = 100;
const DEFAULT_USER_ID = 1;

// Slot requirements
const REQUIRED = { GK: 1, DEF: 4, MID: 3, FWD: 3 };
const POSITION_LABELS = { GK: "Goleiro", DEF: "Defensor", MID: "Meio-campo", FWD: "Atacante" };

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

  // Selection state
  const [starters, setStarters] = useState([]);
  const [reserves, setReserves] = useState([]);
  const [captainId, setCaptainId] = useState(null);

  // UI state
  const [posFilter, setPosFilter] = useState("Todas");
  const [search, setSearch] = useState("");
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

  // ---- Validation ----

  const spent = [...starters, ...reserves].reduce(
    (sum, p) => sum + (p.current_price ?? p.price ?? 0),
    0
  );

  const validate = useCallback(() => {
    const errors = [];
    const total = starters.length + reserves.length;

    if (total < 11) errors.push(`Selecione 11 titulares (faltam ${11 - starters.length}).`);
    if (total > 15) errors.push("Máximo de 15 jogadores (11 titulares + 4 reservas).");

    Object.entries(REQUIRED).forEach(([pos, req]) => {
      const count = starters.filter((p) => p.position === pos).length;
      if (count < req) {
        errors.push(`Faltam ${req - count} ${POSITION_LABELS[pos]}(es) nos titulares.`);
      }
    });

    if (spent > BUDGET_TOTAL) {
      errors.push(`Orçamento excedido em R$ ${(spent - BUDGET_TOTAL).toFixed(1)}M.`);
    }

    if (starters.length === 11 && !captainId) {
      errors.push("Escolha um capitão.");
    }

    return errors;
  }, [starters, reserves, spent, captainId]);

  const errors = validate();

  // ---- Player selection ----

  const selectedIds = new Set([...starters, ...reserves].map((p) => p.id));

  function handleTogglePlayer(player) {
    if (selectedIds.has(player.id)) {
      // Remove from wherever it is
      setStarters((prev) => prev.filter((p) => p.id !== player.id));
      setReserves((prev) => prev.filter((p) => p.id !== player.id));
      if (captainId === player.id) setCaptainId(null);
    } else {
      // Add to starters if slot available, else reserves
      const posCount = starters.filter((p) => p.position === player.position).length;
      const required = REQUIRED[player.position] ?? 0;

      if (posCount < required) {
        setStarters((prev) => [...prev, player]);
      } else if (reserves.length < 4) {
        setReserves((prev) => [...prev, player]);
      }
      // If neither has room, ignore (UI shows disabled)
    }
  }

  function handleRemovePlayer(id) {
    setStarters((prev) => prev.filter((p) => p.id !== id));
    setReserves((prev) => prev.filter((p) => p.id !== id));
    if (captainId === id) setCaptainId(null);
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

  // ---- Filtered players for market panel ----

  const filteredPlayers = allPlayers
    .filter((p) => (posFilter === "Todas" ? true : p.position === posFilter))
    .filter((p) => {
      if (!search.trim()) return true;
      return p.name.toLowerCase().includes(search.toLowerCase());
    });

  // Check if a player can still be added
  function isDisabled(player) {
    if (selectedIds.has(player.id)) return false;
    const posCount = starters.filter((p) => p.position === player.position).length;
    const posRequired = REQUIRED[player.position] ?? 0;
    const starterFull = posCount >= posRequired;
    const reservesFull = reserves.length >= 4;
    return starterFull && reservesFull;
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
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Montar Time</h1>
        <p className="text-slate-400 text-sm mt-1">
          Rodada <strong className="text-white">{round.name}</strong> — Selecione 11 titulares + até 4 reservas
        </p>
      </div>

      {confirmSuccess && (
        <div className="bg-green-900/30 border border-green-700 rounded-lg p-4 text-green-400 font-semibold text-center">
          Time confirmado com sucesso!
        </div>
      )}

      {confirmError && (
        <ErrorMessage message={confirmError} />
      )}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {/* Left: TeamSelector */}
        <div>
          <TeamSelector
            starters={starters}
            reserves={reserves}
            captainId={captainId}
            budget={BUDGET_TOTAL}
            spent={spent}
            onRemovePlayer={handleRemovePlayer}
            onSetCaptain={setCaptainId}
            onConfirm={handleConfirm}
            errors={confirmLoading ? [] : errors}
          />
          {confirmLoading && (
            <div className="flex justify-center mt-4">
              <Spinner />
            </div>
          )}
        </div>

        {/* Right: Player picker */}
        <div className="space-y-4">
          <BudgetBar total={BUDGET_TOTAL} spent={spent} />

          {/* Filters */}
          <div className="flex gap-2 flex-wrap">
            {["Todas", "GK", "DEF", "MID", "FWD"].map((pos) => (
              <button
                key={pos}
                onClick={() => setPosFilter(pos)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
                  posFilter === pos
                    ? "bg-primary text-white"
                    : "bg-slate-700 text-slate-300 hover:bg-slate-600"
                }`}
              >
                {pos}
              </button>
            ))}
          </div>

          <input
            type="text"
            placeholder="Buscar jogador..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white placeholder-slate-400 text-sm focus:outline-none focus:border-primary transition-colors"
          />

          {/* Player list */}
          {playersLoading ? (
            <div className="flex justify-center py-8">
              <Spinner />
            </div>
          ) : (
            <div className="space-y-2 max-h-[600px] overflow-y-auto pr-1">
              {filteredPlayers.map((player) => (
                <PlayerCard
                  key={player.id}
                  player={player}
                  isSelected={selectedIds.has(player.id)}
                  isCaptain={captainId === player.id}
                  onToggle={handleTogglePlayer}
                  onSetCaptain={setCaptainId}
                  disabled={isDisabled(player)}
                />
              ))}
              {filteredPlayers.length === 0 && (
                <p className="text-center text-slate-400 py-8">Nenhum jogador encontrado.</p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function ViewModeTeam({ team }) {
  const players = team.players || [];
  const byPos = (pos) => players.filter((p) => p.position === pos);

  return (
    <div className="space-y-4">
      {/* Team name & score */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-5 flex items-center justify-between">
        <div>
          <p className="text-slate-400 text-xs mb-1">Time</p>
          <h2 className="text-white font-bold text-xl">{team.name || "Meu Time"}</h2>
        </div>
        {team.total_points !== undefined && (
          <div className="text-right">
            <p className="text-slate-400 text-xs mb-1">Pontuação</p>
            <p className="text-secondary font-bold text-3xl">{team.total_points}</p>
            <p className="text-slate-400 text-xs">pontos</p>
          </div>
        )}
      </div>

      {/* Field grid */}
      {["FWD", "MID", "DEF", "GK"].map((pos) => {
        const posPlayers = byPos(pos);
        if (posPlayers.length === 0) return null;
        return (
          <div key={pos}>
            <p className="text-slate-400 text-xs uppercase tracking-widest mb-2">{POSITION_LABELS[pos]}</p>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
              {posPlayers.map((player) => (
                <PlayerCard
                  key={player.id}
                  player={player}
                  isSelected
                  isCaptain={team.captain_id === player.id}
                />
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
