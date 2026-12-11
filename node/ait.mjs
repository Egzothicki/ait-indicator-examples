// Print every market's AIT reading (Node 18+). Uses COA_API_KEY if set, otherwise the free delayed sample.
const BASE = "https://www.clashofais.com/api/data/v1";
const key = process.env.COA_API_KEY?.trim();

const r = await fetch(`${BASE}${key ? "/consensus" : "/sample"}`, {
  headers: { "User-Agent": "ait-examples/1.0", ...(key ? { Authorization: `Bearer ${key}` } : {}) },
});
if (!r.ok) throw new Error(`HTTP ${r.status}: ${await r.text()}`);
const data = await r.json();
const label = (a) => (a >= 65 ? "leaning long" : a <= 35 ? "leaning short" : "split");

console.log(`AIT readings (${data.delayMinutes} min delayed)\n`);
for (const m of data.markets ?? data.consensus ?? []) {
  if (m.ait == null) continue;
  console.log(`${m.market.padStart(6)}  ${String(m.ait).padStart(3)}/100  ${label(m.ait).padEnd(14)} ${m.calls7d.long} long / ${m.calls7d.short} short calls in 7 days`);
}
