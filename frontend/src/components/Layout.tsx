import { useState, useEffect } from "react";
import { NavLink, Outlet } from "react-router";
import { api } from "../api/client";

export function Layout() {
  const [mcpOk, setMcpOk] = useState<boolean | null>(null);

  useEffect(() => {
    api
      .health()
      .then((h) => setMcpOk(h.mcp_connected))
      .catch(() => setMcpOk(false));
  }, []);

  return (
    <div className="app">
      <nav className="sidebar">
        <div className="sidebar-title">ragjson-web</div>
        <ul className="sidebar-nav">
          <li>
            <NavLink to="/" end>
              📂 Browse
            </NavLink>
          </li>
          <li>
            <NavLink to="/query">🔍 Query</NavLink>
          </li>
        </ul>
        <div className="sidebar-health">
          <span className={`health-dot ${mcpOk ? "ok" : "error"}`} />
          {mcpOk === null ? "Checking…" : mcpOk ? "MCP Connected" : "MCP Disconnected"}
        </div>
      </nav>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
