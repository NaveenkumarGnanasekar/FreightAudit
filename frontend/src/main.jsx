import { useState } from "react";
import { createRoot } from "react-dom/client";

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
}
createRoot(document.getElementById("root")).render(<App />);
