export async function api(token, url, body, method) {
  const form = body instanceof FormData;
  const res = await fetch(url, {
    method: method || (body ? "POST" : "GET"),
    headers: { Authorization: `Bearer ${token}`, ...(body && !form && { "Content-Type": "application/json" }) },
    body: form ? body : body && JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${res.status})`);
  return data;
}
export const inr = n => "₹" + Number(n || 0).toLocaleString("en-IN");
export const label = s => ({ lr_no: "LR number", weight_t: "Weight (t)", rate_per_t: "Rate per tonne", trip_date: "Trip date", wait_hours: "Waiting hours", shortage_t: "Shortage (t)" }[s] || s.replaceAll("_", " "));
export function csv(name, rows) {
  if (!rows.length) return;
  const cell = v => `"${String(v).replace(/^[=+\-@]/, "'$&").replaceAll('"', '""')}"`;
  const text = [Object.keys(rows[0]), ...rows.map(Object.values)].map(r => r.map(cell).join(",")).join("\n");
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(new Blob([text], { type: "text/csv" })), download: name });
  a.click();
}
