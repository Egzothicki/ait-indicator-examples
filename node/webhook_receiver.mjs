// Receive the AIT push feed and verify the signature (Node 18+, no dependencies).
//   COA_SIGNING_SECRET=... node webhook_receiver.mjs   # listens on :8080
import { createHmac, timingSafeEqual } from "node:crypto";
import { createServer } from "node:http";

const SECRET = process.env.COA_SIGNING_SECRET;
if (!SECRET) throw new Error("Set COA_SIGNING_SECRET (shown once when you register the webhook)");
const seen = new Set();

function verify(header = "", body) {
  const parts = Object.fromEntries(header.split(",").map((p) => p.split("=", 2)));
  const t = Number(parts.t);
  if (!Number.isFinite(t) || Math.abs(Date.now() / 1000 - t) > 300) return false;
  const expected = createHmac("sha256", SECRET).update(`${parts.t}.`).update(body).digest();
  const got = Buffer.from(parts.v1 ?? "", "hex");
  return got.length === expected.length && timingSafeEqual(got, expected);
}

createServer((req, res) => {
  const chunks = [];
  req.on("data", (c) => chunks.push(c));
  req.on("end", () => {
    const body = Buffer.concat(chunks);
    if (!verify(req.headers["x-coa-signature"], body)) return res.writeHead(401).end();
    res.writeHead(204).end(); // answer fast, work after
    const event = JSON.parse(body.toString("utf8"));
    if (seen.has(event.id)) return;
    seen.add(event.id);
    if (event.type === "consensus.changed") console.log(`${event.data.consensus.market}: AIT ${event.data.consensus.ait}`);
    else if (event.type === "ait.changed") console.log(`${event.data.market}: ${event.data.previousZone} (${event.data.previousAit}) -> ${event.data.zone} (${event.data.ait})`);
    else console.log(event.type, JSON.stringify(event.data).slice(0, 200));
  });
}).listen(Number(process.env.PORT ?? 8080));
