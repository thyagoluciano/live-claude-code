const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function getHeaders(userId = null) {
  const headers = { "Content-Type": "application/json" };
  if (userId) headers["X-User-Id"] = String(userId);
  return headers;
}

async function handleResponse(res) {
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: "Erro desconhecido" }));
    throw new Error(error.detail || "Erro na requisição");
  }
  return res.json();
}

// Players
export async function fetchPlayers(filters = {}) {
  const params = new URLSearchParams(filters);
  return handleResponse(await fetch(`${BASE_URL}/players?${params}`));
}
export async function fetchPlayer(id) {
  return handleResponse(await fetch(`${BASE_URL}/players/${id}`));
}

// Teams
export async function createTeam(userId, teamData) {
  return handleResponse(await fetch(`${BASE_URL}/teams`, {
    method: "POST",
    headers: getHeaders(userId),
    body: JSON.stringify(teamData),
  }));
}
export async function fetchTeam(teamId) {
  return handleResponse(await fetch(`${BASE_URL}/teams/${teamId}`));
}
export async function fetchMyCurrentTeam(userId) {
  return handleResponse(await fetch(`${BASE_URL}/teams/my/current`, { headers: getHeaders(userId) }));
}
export async function fetchMyTeamHistory(userId) {
  return handleResponse(await fetch(`${BASE_URL}/teams/my/history`, { headers: getHeaders(userId) }));
}

// Rounds
export async function fetchRounds() {
  return handleResponse(await fetch(`${BASE_URL}/rounds`));
}
export async function fetchRound(id) {
  return handleResponse(await fetch(`${BASE_URL}/rounds/${id}`));
}
export async function fetchCurrentRound() {
  return handleResponse(await fetch(`${BASE_URL}/rounds/current`));
}

// Ranking
export async function fetchRanking(page = 1, perPage = 20) {
  return handleResponse(await fetch(`${BASE_URL}/ranking?page=${page}&per_page=${perPage}`));
}

// Users
export async function createUser(name, email) {
  return handleResponse(await fetch(`${BASE_URL}/users`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email }),
  }));
}
export async function fetchUser(id) {
  return handleResponse(await fetch(`${BASE_URL}/users/${id}`));
}

// Leagues (stubs para Wave 5)
export async function createLeague(userId, name) {
  return handleResponse(await fetch(`${BASE_URL}/leagues`, {
    method: "POST",
    headers: getHeaders(userId),
    body: JSON.stringify({ name }),
  }));
}
export async function joinLeague(userId, code) {
  return handleResponse(await fetch(`${BASE_URL}/leagues/join`, {
    method: "POST",
    headers: getHeaders(userId),
    body: JSON.stringify({ code }),
  }));
}
export async function fetchMyLeagues(userId) {
  return handleResponse(await fetch(`${BASE_URL}/leagues/my`, { headers: getHeaders(userId) }));
}
export async function fetchLeagueRanking(leagueId) {
  return handleResponse(await fetch(`${BASE_URL}/leagues/${leagueId}/ranking`));
}
export async function setJoker(userId, leagueId, roundId, playerId) {
  return handleResponse(await fetch(`${BASE_URL}/leagues/${leagueId}/joker`, {
    method: "POST",
    headers: getHeaders(userId),
    body: JSON.stringify({ round_id: roundId, player_id: playerId }),
  }));
}

// Auth
export async function register(name, email, password) {
  return handleResponse(await fetch(`${BASE_URL}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password }),
  }));
}
export async function login(email, password) {
  return handleResponse(await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  }));
}
