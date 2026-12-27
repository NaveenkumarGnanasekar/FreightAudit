import { useEffect, useState } from "react";
import { api, inr, csv } from "../api.js";

export default function Dashboard({ token, notify, go }) {
  const [d, setD] = useState(null);
  const [by, setBy] = useState("excess");
  const load = () => api(token, "/api/v1/dashboard").then(setD).catch(e => notify(e.message, true));
  useEffect(() => { load(); }, []);
  if (!d) return <p>Loading…</p>;
  const max = Math.max(1, ...d.vendors.map(v => v[by]));
  return (<>
    <section className="banner">
      <p>Overcharge found</p><strong>{inr(d.excess)}</strong>
      <p>{d.flagged} of {d.bills} audited bills flagged</p>
      <button className="primary" onClick={() => go(d.bills ? "Exceptions" : "Upload")}>{d.bills ? "Review flagged bills" : "Upload your first bill"}</button>
    </section>
    <section><h2>Recovery</h2>
      <progress max={d.claimed || 1} value={d.recovered} />
      <p>{inr(d.recovered)} recovered of {inr(d.claimed)} claimed</p>
    </section>
    <section><h2>Transporters</h2>
      <div className="chips">{["excess", "flagged", "bills"].map(k => <button key={k} aria-pressed={by === k} onClick={() => setBy(k)}>{k === "excess" ? "Overcharge" : k === "flagged" ? "Flagged bills" : "All bills"}</button>)}
        <button onClick={() => csv("transporters.csv", d.vendors)}>Export CSV</button></div>
      {[...d.vendors].sort((a, b) => b[by] - a[by]).map(v => <div className="bar" key={v.vendor}>
        <span>{v.vendor}</span><i style={{ width: `${55 * v[by] / max}%` }} /><b>{by === "excess" ? inr(v[by]) : v[by]}</b></div>)}
    </section>
    <section><h2>Unusual bills</h2>
      {d.anomaly_needs > 0 ? <p>Audit {d.anomaly_needs} more bills to turn this on.</p>
        : <ul>{d.unusual.map(u => <li key={u.id}>{u.vendor}, {u.lr_no}</li>)}</ul>}
    </section>
  </>);
}
