import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { fetchCurrentRound, fetchRanking } from "../services/api";
import Spinner from "../components/Spinner";
import ErrorMessage from "../components/ErrorMessage";
import RankingTable from "../components/RankingTable";
import RoundResults from "../components/RoundResults";

export default function Home() {
  const navigate = useNavigate();

  const [round, setRound] = useState(null);
  const [roundLoading, setRoundLoading] = useState(true);
  const [roundError, setRoundError] = useState(null);

  const [ranking, setRanking] = useState([]);
  const [rankingLoading, setRankingLoading] = useState(true);
  const [rankingError, setRankingError] = useState(null);

  async function loadRound() {
    setRoundLoading(true);
    setRoundError(null);
    try {
      const data = await fetchCurrentRound();
      setRound(data);
    } catch (err) {
      setRoundError(err.message);
    } finally {
      setRoundLoading(false);
    }
  }

  async function loadRanking() {
    setRankingLoading(true);
    setRankingError(null);
    try {
      const data = await fetchRanking(1, 5);
      setRanking(Array.isArray(data) ? data : data.items ?? []);
    } catch (err) {
      setRankingError(err.message);
    } finally {
      setRankingLoading(false);
    }
  }

  useEffect(() => {
    loadRound();
    loadRanking();
  }, []);

  return (
    <div className="space-y-8">
      {/* Hero */}
      <section className="text-center py-6">
        <h1 className="text-3xl md:text-5xl font-bold text-white mb-2">
          Cartola{" "}
          <span className="text-secondary">Copa</span>{" "}
          <span className="text-primary">2026</span>
        </h1>
        <p className="text-slate-400 text-base md:text-lg">
          Monte seu time e dispute a Copa do Mundo FIFA 2026
        </p>
      </section>

      {/* Current Round */}
      <section>
        <h2 className="text-xl font-bold text-white mb-4">Rodada Atual</h2>

        {roundLoading ? (
          <div className="flex justify-center py-8">
            <Spinner size="lg" />
          </div>
        ) : roundError ? (
          <ErrorMessage message={roundError} onRetry={loadRound} />
        ) : round ? (
          <div className="bg-slate-800 rounded-xl border border-slate-700 p-5 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
            <div>
              <p className="text-slate-400 text-xs uppercase tracking-widest mb-1">Rodada</p>
              <h3 className="text-white text-xl font-bold">{round.name || `Rodada ${round.id}`}</h3>
              {round.start_date && (
                <p className="text-slate-400 text-sm mt-1">
                  {formatDate(round.start_date)}
                  {round.end_date ? ` — ${formatDate(round.end_date)}` : ""}
                </p>
              )}
            </div>

            <div className="flex items-center gap-3">
              <StatusBadge status={round.status} />
              {round.status === "open" && (
                <button
                  onClick={() => navigate("/my-team")}
                  className="px-5 py-2.5 bg-primary hover:bg-green-500 text-white font-semibold rounded-lg transition-colors shadow-lg shadow-primary/30"
                >
                  Montar Time
                </button>
              )}
            </div>
          </div>
        ) : (
          <p className="text-slate-400">Nenhuma rodada disponível no momento.</p>
        )}
      </section>

      {/* Results */}
      {round && (round.matches?.length > 0 || round.status === "finished") && (
        <section>
          <h2 className="text-xl font-bold text-white mb-4">Resultados</h2>
          <RoundResults round={round} loading={roundLoading} />
        </section>
      )}

      {/* Mini Ranking */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-white">Top 5 Ranking</h2>
          <button
            onClick={() => navigate("/ranking")}
            className="text-primary text-sm hover:text-green-400 transition-colors"
          >
            Ver completo →
          </button>
        </div>

        {rankingError ? (
          <ErrorMessage message={rankingError} onRetry={loadRanking} />
        ) : (
          <RankingTable ranking={ranking} loading={rankingLoading} />
        )}
      </section>
    </div>
  );
}

function StatusBadge({ status }) {
  const map = {
    open: { label: "Aberta", classes: "bg-blue-900/40 text-blue-400 border-blue-700" },
    finished: { label: "Encerrada", classes: "bg-green-900/40 text-green-400 border-green-700" },
    upcoming: { label: "Em breve", classes: "bg-slate-700/40 text-slate-400 border-slate-600" },
    locked: { label: "Bloqueada", classes: "bg-yellow-900/40 text-yellow-400 border-yellow-700" },
  };
  const badge = map[status] || map.upcoming;
  return (
    <span className={`text-xs font-semibold px-3 py-1.5 rounded-full border ${badge.classes}`}>
      {badge.label}
    </span>
  );
}

function formatDate(dateStr) {
  try {
    return new Date(dateStr).toLocaleDateString("pt-BR", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  } catch {
    return dateStr;
  }
}
