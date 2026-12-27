const STEPS = [
  ["Collect", "The bill, proof of delivery and weight slip are brought together."],
  ["Verify", "Each is read, and a person confirms anything unclear."],
  ["Compare", "Charges are checked against the agreed contract."],
  ["Resolve", "Your team approves the bill or disputes it with evidence."],
];
const LAYERS = [
  ["Web application", "React interface for the accounts team"],
  ["Service layer", "FastAPI with secure, role-based access"],
  ["Document reading", "Image cleanup and OCR"],
  ["Audit engine", "Fixed rules calculate every amount"],
  ["Data", "PostgreSQL records and original documents"],
];

export default function Home({ onLogin }) {
  return (<div className="home">
    <header><b>FreightAudit</b><button className="primary" onClick={onLogin}>Log in</button></header>
    <div className="hero">
      <h1>Pay for the load you moved, at the rate you agreed.</h1>
      <p>FreightAudit helps manufacturers and distributors catch overcharges in transport bills before payment.</p>
      <div className="road"><span>🚚</span></div>
    </div>
    <section><h2>The use case</h2>
      <p>Accounts teams receive large numbers of transport invoices. Each one should be checked against the rate contract, delivery proof and weight slip.</p>
      <p>When volumes are high, checks get skipped. A higher rate or an inflated weight can then be paid without anyone noticing.</p>
    </section>
    <section><h2>Our solution</h2>
      <ol className="steps">{STEPS.map(([t, s]) => <li key={t}><h3>{t}</h3><p>{s}</p></li>)}</ol>
    </section>
    <section><h2>Architecture</h2>
      <div className="stack">{LAYERS.map(([t, s]) => <div key={t}><b>{t}</b><span>{s}</span></div>)}</div>
    </section>
    <footer>FreightAudit, a capstone project</footer>
  </div>);
}
