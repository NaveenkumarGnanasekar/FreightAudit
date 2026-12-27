import { useEffect, useState } from "react";
import { api, inr, csv } from "../api.js";

export default function Disputes({ token, notify }) {
  const [rows, setRows] = useState([]);
  const [show, setShow] = useState("open");
  const load = () => api(token, "/api/v1/disputes").then(setRows).catch(e => notify(e.message, true));
  useEffect(() => { load(); }, []);
  async function close(e, id) {
    e.preventDefault();
    const f = new FormData(e.target);
    try {
      await api(token, `/api/v1/disputes/${id}/close`, { recovered: Number(f.get("recovered")), note: f.get("note") });
      notify("Dispute closed."); load();
    } catch (err) { notify(err.message, true); }
  }
  const shown = rows.filter(r => show === "all" || r.status === show);
  return (<section><h2>Disputes</h2>
    <div className="chips">{["open", "closed", "all"].map(s => <button key={s} aria-pressed={show === s} onClick={() => setShow(s)}>{s}</button>)}
      <button onClick={() => csv("disputes.csv", shown)}>Export CSV</button></div>
    {shown.length === 0 && <p>No disputes here.</p>}
    {shown.map(r => <article key={r.id}>
      <h3>{r.vendor}, {r.lr_no}</h3>
      <progress max={r.claimed || 1} value={r.recovered} />
      <p>{inr(r.recovered)} recovered of {inr(r.claimed)}. {r.note}</p>
      {r.status === "open" && <form className="row" onSubmit={e => close(e, r.id)}>
        <input name="recovered" type="number" step="any" min="0" placeholder="Amount recovered" required />
        <input name="note" placeholder="Outcome" minLength="3" required /><button>Close dispute</button></form>}
    </article>)}
  </section>);
}
