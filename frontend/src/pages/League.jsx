import { useState, useEffect } from "react";
import LeagueCard from "../components/LeagueCard";
import RankingTable from "../components/RankingTable";
import Spinner from "../components/Spinner";
import ErrorMessage from "../components/ErrorMessage";
import {
  createLeague,
  joinLeague,
  fetchMyLeagues,
  fetchLeagueRanking,
  fetchCurrentRound,
  fetchPlayers,
  setJoker,
} from "../services/api";

const USER_ID = 1;

export default function League() {
  const [leagues, setLeagues] = useState([]);
  const [selectedLeague, setSelectedLeague] = useState(null);
  const [leagueRanking, setLeagueRanking] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showJoinModal, setShowJoinModal] = useState(false);
  const [loading, setLoading] = useState(true);
  const [rankingLoading, setRankingLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadLeagues();
  }, []);

  async function loadLeagues() {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchMyLeagues(USER_ID);
      setLeagues(data.leagues ?? []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleSelectLeague(league) {
    setSelectedLeague(league);
    setLeagueRanking(null);
    setRankingLoading(true);
    try {
      const data = await fetchLeagueRanking(league.id);
      setLeagueRanking(data);
    } catch (err) {
      setLeagueRanking([]);
    } finally {
      setRankingLoading(false);
    }
  }

  function handleBack() {
    setSelectedLeague(null);
    setLeagueRanking(null);
  }

  return (
    <div className="max-w-4xl mx-auto">
      {selectedLeague ? (
        <LeagueDetail
          league={selectedLeague}
          ranking={leagueRanking ?? []}
          rankingLoading={rankingLoading}
          onBack={handleBack}
          userId={USER_ID}
        />
      ) : (
        <LeagueList
          leagues={leagues}
          loading={loading}
          error={error}
          onSelectLeague={handleSelectLeague}
          onOpenCreate={() => setShowCreateModal(true)}
          onOpenJoin={() => setShowJoinModal(true)}
          onRetry={loadLeagues}
        />
      )}

      {showCreateModal && (
        <CreateLeagueModal
          onClose={() => setShowCreateModal(false)}
          onSuccess={() => {
            setShowCreateModal(false);
            loadLeagues();
          }}
        />
      )}

      {showJoinModal && (
        <JoinLeagueModal
          onClose={() => setShowJoinModal(false)}
          onSuccess={() => {
            setShowJoinModal(false);
            loadLeagues();
          }}
        />
      )}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* LeagueList                                                                  */
/* -------------------------------------------------------------------------- */

function LeagueList({ leagues, loading, error, onSelectLeague, onOpenCreate, onOpenJoin, onRetry }) {
  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <h1 className="text-2xl font-bold text-white">Minhas Ligas</h1>
        <div className="flex gap-3">
          <button
            onClick={onOpenCreate}
            className="px-4 py-2 bg-primary hover:bg-green-700 text-white font-semibold rounded-lg transition-colors text-sm"
          >
            + Criar Liga
          </button>
          <button
            onClick={onOpenJoin}
            className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white font-semibold rounded-lg transition-colors text-sm"
          >
            Entrar em Liga
          </button>
        </div>
      </div>

      {/* Content */}
      {loading ? (
        <div className="flex justify-center py-16">
          <Spinner size="lg" />
        </div>
      ) : error ? (
        <ErrorMessage message={error} onRetry={onRetry} />
      ) : leagues.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 gap-4 text-center">
          <div className="text-5xl">🏆</div>
          <p className="text-slate-400 text-base max-w-sm">
            Você ainda não está em nenhuma liga. Crie ou entre em uma!
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {leagues.map((league) => (
            <LeagueCard
              key={league.id}
              league={league}
              onClick={() => onSelectLeague(league)}
            />
          ))}
        </div>
      )}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* LeagueDetail                                                                */
/* -------------------------------------------------------------------------- */

function LeagueDetail({ league, ranking, rankingLoading, onBack, userId }) {
  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center gap-3">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-slate-400 hover:text-white transition-colors text-sm font-medium self-start"
        >
          ← Voltar
        </button>
        <div className="flex flex-col sm:flex-row sm:items-center gap-2 sm:gap-4">
          <h1 className="text-2xl font-bold text-white">{league.name}</h1>
          <span className="font-mono text-sm bg-slate-900 border border-slate-700 text-primary px-2.5 py-1 rounded-md tracking-widest font-semibold self-start">
            {league.code}
          </span>
        </div>
      </div>

      {/* Ranking */}
      <RankingTable
        ranking={ranking}
        currentUserId={USER_ID}
        isLeague
        loading={rankingLoading}
      />

      {/* Joker section */}
      <JokerSection leagueId={league.id} userId={userId} />
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* JokerSection                                                                */
/* -------------------------------------------------------------------------- */

function JokerSection({ leagueId, userId }) {
  const [round, setRound] = useState(null);
  const [players, setPlayers] = useState([]);
  const [selectedPlayerId, setSelectedPlayerId] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [successMessage, setSuccessMessage] = useState(null);

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const [roundData, playersData] = await Promise.all([
          fetchCurrentRound(),
          fetchPlayers(),
        ]);
        setRound(roundData);
        const list = Array.isArray(playersData) ? playersData : playersData.items ?? [];
        setPlayers(list);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  async function handleSetJoker() {
    if (!selectedPlayerId || !round) return;
    setSubmitting(true);
    setError(null);
    try {
      await setJoker(userId, leagueId, round.id, Number(selectedPlayerId));
      setSuccessMessage("Coringa definido!");
      setTimeout(() => setSuccessMessage(null), 3000);
      setSelectedPlayerId("");
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-6">
        <Spinner size="sm" />
      </div>
    );
  }

  if (!round || round.status !== "open") {
    return null;
  }

  const POSITION_ORDER = ["GK", "DEF", "MID", "FWD"];
  const grouped = POSITION_ORDER.reduce((acc, pos) => {
    acc[pos] = players.filter((p) => p.position === pos);
    return acc;
  }, {});

  return (
    <div className="bg-slate-800 border border-yellow-400/40 rounded-xl p-5 flex flex-col gap-4">
      {/* Section header */}
      <div className="flex items-center gap-2">
        <span className="text-yellow-400 text-lg">🃏</span>
        <h2 className="text-yellow-400 font-bold text-base">
          Meu Coringa — Rodada Atual
        </h2>
        <span className="ml-auto text-xs text-slate-400 font-medium bg-slate-900 px-2 py-0.5 rounded">
          {round.name ?? `Rodada ${round.id}`}
        </span>
      </div>

      {/* Select */}
      <select
        value={selectedPlayerId}
        onChange={(e) => setSelectedPlayerId(e.target.value)}
        disabled={submitting}
        className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-yellow-400 transition-colors disabled:opacity-50"
      >
        <option value="">Selecione o jogador coringa...</option>
        {POSITION_ORDER.map((pos) =>
          grouped[pos].length > 0 ? (
            <optgroup key={pos} label={pos}>
              {grouped[pos].map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} — {p.country}
                </option>
              ))}
            </optgroup>
          ) : null
        )}
      </select>

      {/* Error */}
      {error && <ErrorMessage message={error} />}

      {/* Success badge */}
      {successMessage && (
        <div className="flex items-center gap-2 bg-green-600/20 border border-green-500/40 text-green-400 text-sm font-semibold rounded-lg px-4 py-2">
          <span>✓</span>
          <span>{successMessage}</span>
        </div>
      )}

      {/* Submit button */}
      <button
        onClick={handleSetJoker}
        disabled={!selectedPlayerId || submitting}
        className="flex items-center justify-center gap-2 px-4 py-2 bg-yellow-500 hover:bg-yellow-600 text-black font-bold rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm"
      >
        {submitting && <Spinner size="sm" />}
        Definir Coringa
      </button>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* CreateLeagueModal                                                           */
/* -------------------------------------------------------------------------- */

function CreateLeagueModal({ onClose, onSuccess }) {
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) return;

    setLoading(true);
    setError(null);
    try {
      await createLeague(USER_ID, trimmed);
      onSuccess();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <Modal onClose={onClose}>
      <h2 className="text-xl font-bold text-white mb-5">Criar Liga</h2>
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <div className="flex flex-col gap-1.5">
          <label className="text-sm text-slate-400 font-medium">Nome da liga</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Ex: Os Craques do Copa"
            maxLength={60}
            className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-primary transition-colors"
          />
        </div>

        {error && <ErrorMessage message={error} />}

        <div className="flex gap-3 justify-end pt-1">
          <button
            type="button"
            onClick={onClose}
            disabled={loading}
            className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white font-semibold rounded-lg transition-colors text-sm disabled:opacity-50"
          >
            Cancelar
          </button>
          <button
            type="submit"
            disabled={loading || !name.trim()}
            className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg transition-colors text-sm disabled:opacity-50 flex items-center gap-2"
          >
            {loading && <Spinner size="sm" />}
            Criar
          </button>
        </div>
      </form>
    </Modal>
  );
}

/* -------------------------------------------------------------------------- */
/* JoinLeagueModal                                                             */
/* -------------------------------------------------------------------------- */

function JoinLeagueModal({ onClose, onSuccess }) {
  const [code, setCode] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  function handleCodeChange(e) {
    const value = e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 6);
    setCode(value);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (code.length !== 6) return;

    setLoading(true);
    setError(null);
    try {
      await joinLeague(USER_ID, code);
      onSuccess();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <Modal onClose={onClose}>
      <h2 className="text-xl font-bold text-white mb-5">Entrar em Liga</h2>
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <div className="flex flex-col gap-1.5">
          <label className="text-sm text-slate-400 font-medium">Código da liga</label>
          <input
            type="text"
            value={code}
            onChange={handleCodeChange}
            placeholder="Ex: A3F7K9"
            className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white placeholder-slate-500 font-mono tracking-widest text-center text-lg uppercase focus:outline-none focus:border-primary transition-colors"
          />
          <p className="text-xs text-slate-500 text-center">
            {code.length}/6 caracteres
          </p>
        </div>

        {error && <ErrorMessage message={error} />}

        <div className="flex gap-3 justify-end pt-1">
          <button
            type="button"
            onClick={onClose}
            disabled={loading}
            className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white font-semibold rounded-lg transition-colors text-sm disabled:opacity-50"
          >
            Cancelar
          </button>
          <button
            type="submit"
            disabled={loading || code.length !== 6}
            className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg transition-colors text-sm disabled:opacity-50 flex items-center gap-2"
          >
            {loading && <Spinner size="sm" />}
            Entrar
          </button>
        </div>
      </form>
    </Modal>
  );
}

/* -------------------------------------------------------------------------- */
/* Modal (overlay compartilhado)                                              */
/* -------------------------------------------------------------------------- */

function Modal({ onClose, children }) {
  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      onClick={onClose}
    >
      <div
        className="bg-slate-800 rounded-xl p-6 w-full max-w-md mx-4 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {children}
      </div>
    </div>
  );
}
