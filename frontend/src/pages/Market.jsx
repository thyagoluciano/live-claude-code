import { useState, useEffect } from "react";
import { fetchPlayers } from "../services/api";
import PlayerCard from "../components/PlayerCard";
import Spinner from "../components/Spinner";
import ErrorMessage from "../components/ErrorMessage";

const POSITIONS = ["Todas", "GK", "DEF", "MID", "FWD"];
const SORT_OPTIONS = [
  { value: "price_desc", label: "Maior preço" },
  { value: "price_asc", label: "Menor preço" },
  { value: "name_asc", label: "Nome A-Z" },
];

export default function Market() {
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [search, setSearch] = useState("");
  const [positionFilter, setPositionFilter] = useState("Todas");
  const [sortBy, setSortBy] = useState("price_desc");

  async function loadPlayers() {
    setLoading(true);
    setError(null);
    try {
      const filters = {};
      if (positionFilter !== "Todas") filters.position = positionFilter;
      const data = await fetchPlayers(filters);
      setPlayers(Array.isArray(data) ? data : data.items ?? []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadPlayers();
  }, [positionFilter]);

  const filteredAndSorted = players
    .filter((p) => {
      if (!search.trim()) return true;
      return (
        p.name.toLowerCase().includes(search.toLowerCase()) ||
        p.country.toLowerCase().includes(search.toLowerCase())
      );
    })
    .sort((a, b) => {
      const priceA = a.current_price ?? a.price ?? 0;
      const priceB = b.current_price ?? b.price ?? 0;
      if (sortBy === "price_desc") return priceB - priceA;
      if (sortBy === "price_asc") return priceA - priceB;
      if (sortBy === "name_asc") return a.name.localeCompare(b.name);
      return 0;
    });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Mercado de Jogadores</h1>
        <p className="text-slate-400 text-sm mt-1">
          Explore os jogadores disponíveis para escalar no seu time.
        </p>
      </div>

      {/* Filters */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4 flex flex-col sm:flex-row gap-3">
        {/* Search */}
        <div className="flex-1">
          <input
            type="text"
            placeholder="Buscar por nome ou país..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white placeholder-slate-400 text-sm focus:outline-none focus:border-primary transition-colors"
          />
        </div>

        {/* Position filter */}
        <select
          value={positionFilter}
          onChange={(e) => setPositionFilter(e.target.value)}
          className="bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-primary transition-colors"
        >
          {POSITIONS.map((pos) => (
            <option key={pos} value={pos}>
              {pos === "Todas" ? "Todas as posições" : pos}
            </option>
          ))}
        </select>

        {/* Sort */}
        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          className="bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-primary transition-colors"
        >
          {SORT_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>

      {/* Results count */}
      {!loading && !error && (
        <p className="text-slate-400 text-sm">
          {filteredAndSorted.length} jogador{filteredAndSorted.length !== 1 ? "es" : ""} encontrado{filteredAndSorted.length !== 1 ? "s" : ""}
        </p>
      )}

      {/* Content */}
      {loading ? (
        <div className="flex justify-center py-16">
          <Spinner size="lg" />
        </div>
      ) : error ? (
        <ErrorMessage message={error} onRetry={loadPlayers} />
      ) : filteredAndSorted.length === 0 ? (
        <div className="text-center py-16">
          <p className="text-slate-400">Nenhum jogador encontrado com os filtros aplicados.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {filteredAndSorted.map((player) => (
            <PlayerCard
              key={player.id}
              player={player}
            />
          ))}
        </div>
      )}
    </div>
  );
}
