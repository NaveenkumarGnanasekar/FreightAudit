import { useEffect, useState } from "react";
import { api, inr, label } from "../api.js";

export default function Exceptions({ token, notify }) {
  const [rows, setRows] = useState([]);
  const [q, setQ] = useState("");
  const [sort, setSort] = useState("excess");
  const [item, setItem] = useState(null);
  const [images, setImages] = useState([]);
  const [zoom, setZoom] = useState(null);
  const [note, setNote] = useState("");
  const fail = e => notify(e.message, true);
  const load = () => api(token, "/api/v1/review").then(setRows).catch(fail);
  useEffect(() => { load(); }, []);

  async function open(id) {
    try {
      const d = await api(token, `/api/v1/review/${id}`);
      const files = await Promise.all(d.documents.map(async doc => {
        const res = await fetch(`/api/v1/review/file/${doc.id}`, { headers: { Authorization: `Bearer ${token}` } });
        if (!res.ok) throw new Error("Could not load a document image.");
        const blob = await res.blob();
        return { ...doc, url: URL.createObjectURL(blob), pdf: blob.type === "application/pdf" };
      }));
      setItem(d); setImages(files); setNote("");
    } catch (e) { fail(e); }
  }
  async function decide(action) {
    if (note.trim().length < 3) return notify("Write a reason first.", true);
    try {
      await api(token, `/api/v1/review/${item.id}/decision`, { action, note });
      notify(action === "dispute" ? "Dispute raised." : "Bill approved."); setItem(null); load();
    } catch (e) { fail(e); }
  }
  const shown = rows.filter(r => `${r.vendor} ${r.lr_no}`.toLowerCase().includes(q.toLowerCase()))
    .sort((a, b) => sort === "excess" ? b.excess - a.excess : a.id - b.id);
  const total = item?.billed.total || 0;
  return (<>
    <section><h2>Exception queue</h2>
      <div className="row"><input aria-label="Search" placeholder="Search transporter or LR" value={q} onChange={e => setQ(e.target.value)} />
        <select aria-label="Sort" value={sort} onChange={e => setSort(e.target.value)}><option value="excess">Largest first</option><option value="old">Oldest first</option></select></div>
      {shown.length === 0 && <p>No bills waiting. Run an audit to add some.</p>}
      {shown.map(r => <button key={r.id} className="ticket" aria-pressed={item?.id === r.id} onClick={() => open(r.id)}>
        <span>{r.vendor}</span><span>{r.lr_no}</span><b>{inr(r.excess)}</b></button>)}
    </section>
    {item && <section><h2>{item.vendor}, {item.lr_no}</h2>
      {[["Billed", total], ["Payable", total - item.excess]].map(([n, v]) => <div className="bar" key={n}>
        <span>{n}</span><i style={{ width: `${55 * Math.max(v, 0) / (total || 1)}%` }} /><b>{inr(v)}</b></div>)}
      {item.findings.map((f, i) => <details key={i} open><summary>{label(f.rule)}: {inr(f.excess)}</summary><p>{f.note}</p></details>)}
      <h3>Evidence</h3>
      <div className="thumbs">{images.map(d => d.pdf ? <a key={d.id} href={d.url} target="_blank">Open {label(d.type)} PDF</a>
        : <button key={d.id} onClick={() => setZoom(d)}><img src={d.url} alt={label(d.type)} />{label(d.type)}</button>)}</div>
      <label>Reason<input value={note} onChange={e => setNote(e.target.value)} /></label>
      <button className="primary" onClick={() => decide("dispute")}>Raise dispute</button>
      <button onClick={() => decide("approve")}>Approve anyway</button>
    </section>}
    {zoom && <button className="zoom" onClick={() => setZoom(null)} aria-label="Close image"><img src={zoom.url} alt={label(zoom.type)} /></button>}
  </>);
}
