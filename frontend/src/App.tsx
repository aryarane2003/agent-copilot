import { FormEvent, useState } from "react";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

type AgentEvent =
  | { type: "tool_call"; name: string; input: unknown }
  | { type: "tool_result"; name: string; output: string; latency_ms: number }
  | { type: "answer"; text: string }
  | { type: "error"; text: string }
  | { type: "done" };

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token") ?? "");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [authError, setAuthError] = useState("");

  const [question, setQuestion] = useState("");
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [busy, setBusy] = useState(false);

  async function auth(path: "login" | "register", e: FormEvent) {
    e.preventDefault();
    setAuthError("");
    const res = await fetch(`${API}/auth/${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) {
      setAuthError((await res.json()).detail ?? "Request failed");
      return;
    }
    const data = await res.json();
    localStorage.setItem("token", data.access_token);
    setToken(data.access_token);
  }

  async function ask(e: FormEvent) {
    e.preventDefault();
    setEvents([]);
    setBusy(true);
    const res = await fetch(`${API}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ question }),
    });
    if (!res.ok || !res.body) {
      setEvents([{ type: "error", text: `Request failed (${res.status})` }]);
      setBusy(false);
      return;
    }
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split("\n\n");
      buffer = parts.pop() ?? "";
      for (const part of parts) {
        if (part.startsWith("data: ")) {
          setEvents((prev) => [...prev, JSON.parse(part.slice(6)) as AgentEvent]);
        }
      }
    }
    setBusy(false);
  }

  if (!token) {
    return (
      <main style={{ maxWidth: 360, margin: "4rem auto", fontFamily: "system-ui" }}>
        <h1>Agent Copilot</h1>
        <form style={{ display: "grid", gap: 8 }}>
          <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <input placeholder="Password (8+ chars)" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          <button onClick={(e) => auth("login", e)}>Log in</button>
          <button onClick={(e) => auth("register", e)}>Register</button>
          {authError && <p style={{ color: "crimson" }}>{authError}</p>}
        </form>
      </main>
    );
  }

  return (
    <main style={{ maxWidth: 720, margin: "2rem auto", fontFamily: "system-ui" }}>
      <header style={{ display: "flex", justifyContent: "space-between" }}>
        <h1>Agent Copilot</h1>
        <button onClick={() => { localStorage.removeItem("token"); setToken(""); }}>Log out</button>
      </header>

      <form onSubmit={ask} style={{ display: "flex", gap: 8 }}>
        <input
          style={{ flex: 1 }}
          placeholder="Ask about your documents..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button disabled={busy || !question}>{busy ? "Thinking..." : "Ask"}</button>
      </form>

      <section style={{ marginTop: 24 }}>
        {events.map((ev, i) => {
          if (ev.type === "tool_call")
            return <pre key={i}>🔧 {ev.name}({JSON.stringify(ev.input)})</pre>;
          if (ev.type === "tool_result")
            return <pre key={i}>↳ {ev.latency_ms}ms: {ev.output}</pre>;
          if (ev.type === "answer") return <p key={i}><strong>{ev.text}</strong></p>;
          if (ev.type === "error") return <p key={i} style={{ color: "crimson" }}>{ev.text}</p>;
          return null;
        })}
      </section>
    </main>
  );
}
