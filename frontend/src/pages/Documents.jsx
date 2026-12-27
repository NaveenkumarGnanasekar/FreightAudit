import { useState } from "react";
import { api, label } from "../api.js";

const TYPES = { bill: "Bill", pod: "Proof of delivery", weight_slip: "Weight slip" };

export default function Documents({ token, notify }) {
  const [type, setType] = useState("bill");
  const [doc, setDoc] = useState(null);
  const [preview, setPreview] = useState(null);
  const [values, setValues] = useState({});
  const [done, setDone] = useState({});
  const [busy, setBusy] = useState(false);
  const [over, setOver] = useState(false);

  function show(d) {
    setDoc(d);
    setValues(Object.fromEntries(Object.entries(d.fields).map(([k, f]) => [k, f.value ?? ""])));
    setDone(x => ({ ...x, [d.doc_type]: d.id }));
  }
  async function upload(file) {
    if (!file || busy) return;
    const body = new FormData();
    body.append("doc_type", type);
    body.append("file", file);
    setBusy(true); setDoc(null);
    setPreview(file.type.startsWith("image/") ? URL.createObjectURL(file) : null);
    try { show(await api(token, "/api/v1/documents", body)); notify("Document read."); }
    catch (e) { notify(e.message, true); }
    setBusy(false);
  }
  async function confirm() {
    const clean = Object.fromEntries(Object.entries(values).map(([k, v]) => [k, v === "" ? null : v]));
    try { show(await api(token, `/api/v1/documents/${doc.id}`, clean, "PUT")); notify("Fields confirmed."); }
    catch (e) { notify(e.message, true); }
  }
  return (<section>
    <h2>Upload documents</h2>
    <div className="chips">{Object.entries(TYPES).map(([k, t]) =>
      <button key={k} aria-pressed={type === k} onClick={() => { setType(k); setDoc(null); setPreview(null); }}>{done[k] ? `✓ ${t} #${done[k]}` : t}</button>)}</div>
    <label className={"drop" + (over ? " over" : "")}
      onDragOver={e => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)}
      onDrop={e => { e.preventDefault(); setOver(false); upload(e.dataTransfer.files[0]); }}>
      {busy ? "Reading the document…" : `Drop the ${TYPES[type].toLowerCase()} here, or click to choose`}
      <input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={e => { upload(e.target.files[0]); e.target.value = ""; }} />
    </label>
    <div className="split">
      {preview && <img src={preview} alt="Uploaded document" />}
      {doc && <div><h3>Document #{doc.id}</h3>
        {Object.entries(doc.fields).map(([k, f]) => <label key={k} className={f.needs_review ? "check" : ""}>
          {label(k)}{f.needs_review ? " (check this)" : ""}
          <input value={values[k]} onChange={e => setValues({ ...values, [k]: e.target.value })} /></label>)}
        <button className="primary" onClick={confirm}>Confirm fields</button></div>}
    </div>
  </section>);
}
