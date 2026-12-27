import { useState } from "react";
import { api, inr, label } from "../api.js";

const FIELDS = [["vendor", "Transporter", "text", ""], ["valid_from", "Valid from", "date", ""], ["valid_to", "Valid to", "date", ""],
  ["rate_per_t", "Rate per tonne", "number", ""], ["free_hours", "Free hours", "number", 6], ["detention_per_hour", "Detention per hour", "number", 200]];

export default function Match({ token, notify, go }) {
  const [result, setResult] = useState(null);
  async function addContract(e) {
    e.preventDefault();
    const { vendor, valid_from, valid_to, ...t } = Object.fromEntries(new FormData(e.target));
    try {
      await api(token, "/api/v1/contracts", { vendor, valid_from, valid_to, terms: Object.fromEntries(Object.entries(t).map(([k, v]) => [k, Number(v)])) });
      notify("Contract saved.");
    } catch (err) { notify(err.message, true); }
  }
  async function run(e) {
    e.preventDefault();
    setResult(null);
    try { setResult(await api(token, `/api/v1/match/${new FormData(e.target).get("id")}`, {})); }
    catch (err) { notify(err.message, true); }
  }
  return (<>
    <section><h2>Audit a bill</h2>
      <form onSubmit={run} className="row"><label>Bill document number<input name="id" type="number" min="1" required /></label><button className="primary">Run audit</button></form>
      {result && <div className="result">
        <h3>{result.findings.length ? `Overcharge of ${inr(result.total_excess)}` : "This bill matches the contract"}</h3>
        {result.findings.map((f, i) => <details key={i}><summary>{label(f.rule)}: {inr(f.excess)}</summary><p>{f.note}</p></details>)}
        {result.findings.length > 0 && <button onClick={() => go("Exceptions")}>Open in exceptions</button>}
      </div>}
    </section>
    <section><h2>Add a contract</h2>
      <form onSubmit={addContract} className="fields">
        {FIELDS.map(([n, t, type, v]) => <label key={n}>{t}<input name={n} type={type} step="any" defaultValue={v} required /></label>)}
        <button className="primary">Save contract</button>
      </form>
    </section>
  </>);
}
