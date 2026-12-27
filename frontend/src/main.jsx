import { useState } from "react";
import { createRoot } from "react-dom/client";
<<<<<<< HEAD
import Home from "./pages/Home.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Documents from "./pages/Documents.jsx";
import Match from "./pages/Match.jsx";
import Exceptions from "./pages/Exceptions.jsx";
import Disputes from "./pages/Disputes.jsx";
import "./styles/app.css";

const TABS = { Overview: Dashboard, Upload: Documents, Audit: Match, Exceptions, Disputes };

function App() {
  const [token, setToken] = useState(sessionStorage.getItem("token") || "");
  const [tab, setTab] = useState("Overview");
  const [showLogin, setShowLogin] = useState(false);
  const [toast, setToast] = useState(null);
  const notify = (text, bad) => { setToast({ text, bad }); setTimeout(() => setToast(null), 4000); };
  function save(t) { sessionStorage.setItem("token", t); setToken(t); if (!t) setShowLogin(false); }
  async function login(e) {
    e.preventDefault();
    try {
      const res = await fetch("/api/v1/login", { method: "POST", body: new URLSearchParams(new FormData(e.target)) });
      if (res.ok) save((await res.json()).access_token);
      else notify("Wrong email or password.", true);
    } catch { notify("Could not reach the backend.", true); }
  }
  const Page = TABS[tab];
  return (<>
    {!token && !showLogin ? <Home onLogin={() => setShowLogin(true)} /> : !token ? <div className="login">
      <div className="hero"><h1>FreightAudit</h1><p>Pay for the load you moved, at the rate you agreed.</p><div className="road"><span>🚚</span></div></div>
      <form onSubmit={login}><h2>Log in</h2>
        <label>Email<input name="username" type="email" required /></label>
        <label>Password<input name="password" type="password" required /></label>
        <button className="primary">Log in</button>
        <button type="button" onClick={() => setShowLogin(false)}>Back to home</button>
      </form>
    </div> : <div className="shell">
      <aside><h1>FreightAudit</h1>
        <nav>{Object.keys(TABS).map(t => <button key={t} aria-current={t === tab ? "page" : undefined} onClick={() => setTab(t)}>{t}</button>)}</nav>
        <button onClick={() => save("")}>Log out</button>
      </aside>
      <main><Page token={token} notify={notify} go={setTab} /></main>
    </div>}
    {toast && <div role="status" className={"toast" + (toast.bad ? " bad" : "")}>{toast.text}</div>}
  </>);
=======

function App() {
  const [f, setF] = useState({ rate: 2650, weight: 20, slip: 18.2, contract: 2400 });
  const [out, setOut] = useState("");
  async function run() {
    try {
      const res = await fetch("/api/v1/audit", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          bill: { vendor: "V1", lr_no: `LR${Date.now()}`, rate_per_t: f.rate, weight_t: f.weight, total: f.rate * f.weight },
          contract: { rate_per_t: f.contract }, proof: { weight_t: f.slip },
        }),
      });
      setOut(JSON.stringify(await res.json(), null, 2));
    } catch { setOut("Could not reach the backend."); }
  }
  return (<main>
    <h1>FreightAudit</h1>
    {Object.keys(f).map(k => <label key={k}>{k} <input type="number" value={f[k]} onChange={e => setF({ ...f, [k]: Number(e.target.value) })} /></label>)}
    <button onClick={run}>Audit bill</button>
    <pre>{out}</pre>
  </main>);
>>>>>>> c166077caf9b88c329d011c5823808c8dd8b2865
}
createRoot(document.getElementById("root")).render(<App />);
