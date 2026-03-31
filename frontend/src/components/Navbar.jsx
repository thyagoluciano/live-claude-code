import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

const links = [
  { to: "/", label: "Home" },
  { to: "/my-team", label: "Meu Time" },
  { to: "/market", label: "Mercado" },
  { to: "/ranking", label: "Ranking" },
  { to: "/leagues", label: "Ligas" },
];

export default function Navbar() {
  const { currentUser, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  return (
    <nav className="bg-slate-800 border-b border-slate-700 sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center gap-2">
            <span className="text-2xl">⚽</span>
            <span className="text-white font-bold text-lg leading-tight">
              Cartola{" "}
              <span className="text-secondary">Copa</span>{" "}
              <span className="text-primary">2026</span>
            </span>
          </div>

          {/* Links desktop */}
          <ul className="hidden md:flex items-center gap-1">
            {links.map(({ to, label }) => (
              <li key={to}>
                <NavLink
                  to={to}
                  end={to === "/"}
                  className={({ isActive }) =>
                    `px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                      isActive
                        ? "bg-primary/20 text-primary"
                        : "text-slate-300 hover:text-white hover:bg-slate-700"
                    }`
                  }
                >
                  {label}
                </NavLink>
              </li>
            ))}
          </ul>

          {/* Usuário + Sair (desktop) */}
          {currentUser && (
            <div className="hidden md:flex items-center gap-3">
              <span className="text-slate-300 text-sm font-medium truncate max-w-[140px]">
                {currentUser.name}
              </span>
              <button
                onClick={handleLogout}
                className="px-3 py-1.5 text-sm font-medium text-slate-300 hover:text-white hover:bg-slate-700 rounded-md border border-slate-600 transition-colors"
              >
                Sair
              </button>
            </div>
          )}

          {/* Mobile: links + sair */}
          <div className="flex md:hidden items-center gap-1">
            <ul className="flex items-center gap-1 overflow-x-auto">
              {links.map(({ to, label }) => (
                <li key={to} className="flex-shrink-0">
                  <NavLink
                    to={to}
                    end={to === "/"}
                    className={({ isActive }) =>
                      `px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                        isActive
                          ? "bg-primary/20 text-primary"
                          : "text-slate-300 hover:text-white hover:bg-slate-700"
                      }`
                    }
                  >
                    {label}
                  </NavLink>
                </li>
              ))}
            </ul>
            {currentUser && (
              <button
                onClick={handleLogout}
                className="flex-shrink-0 ml-1 px-2 py-1.5 text-xs font-medium text-slate-300 hover:text-white hover:bg-slate-700 rounded-md border border-slate-600 transition-colors"
              >
                Sair
              </button>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
