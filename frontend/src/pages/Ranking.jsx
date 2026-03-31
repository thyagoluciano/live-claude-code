import { useState, useEffect } from "react";
import { fetchRanking } from "../services/api";
import RankingTable from "../components/RankingTable";
import ErrorMessage from "../components/ErrorMessage";

const DEFAULT_USER_ID = 1;
const PER_PAGE = 20;

export default function Ranking() {
  const [ranking, setRanking] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);

  async function loadRanking(p = 1) {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchRanking(p, PER_PAGE);
      const items = Array.isArray(data) ? data : data.items ?? [];
      setRanking(items);
      setHasMore(items.length === PER_PAGE);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadRanking(page);
  }, [page]);

  function handlePrev() {
    if (page > 1) setPage((p) => p - 1);
  }

  function handleNext() {
    if (hasMore) setPage((p) => p + 1);
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Ranking Geral</h1>
        <p className="text-slate-400 text-sm mt-1">
          Classificação de todos os participantes do Cartola Copa 2026
        </p>
      </div>

      {/* Error */}
      {error && (
        <ErrorMessage message={error} onRetry={() => loadRanking(page)} />
      )}

      {/* Table */}
      <RankingTable
        ranking={ranking}
        currentUserId={DEFAULT_USER_ID}
        loading={loading}
      />

      {/* Pagination */}
      {!loading && !error && ranking.length > 0 && (
        <div className="flex items-center justify-between mt-4">
          <button
            onClick={handlePrev}
            disabled={page === 1}
            className={`
              px-5 py-2 rounded-lg font-semibold text-sm transition-colors
              ${page === 1
                ? "bg-slate-700 text-slate-500 cursor-not-allowed"
                : "bg-slate-700 text-white hover:bg-slate-600"
              }
            `}
          >
            ← Anterior
          </button>

          <span className="text-slate-400 text-sm">
            Página <strong className="text-white">{page}</strong>
          </span>

          <button
            onClick={handleNext}
            disabled={!hasMore}
            className={`
              px-5 py-2 rounded-lg font-semibold text-sm transition-colors
              ${!hasMore
                ? "bg-slate-700 text-slate-500 cursor-not-allowed"
                : "bg-slate-700 text-white hover:bg-slate-600"
              }
            `}
          >
            Próxima →
          </button>
        </div>
      )}
    </div>
  );
}
