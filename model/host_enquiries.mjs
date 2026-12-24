// Runs on Netlify at /api/enquiries. Emails each enquiry straight to Tanks-Alot, thanks the visitor, and keeps nothing:
// no form store, no database, no copy to the site owner, and no names or addresses in the logs.
// Settings on the site: RESEND_API_KEY, MAIL_FROM (an address on tanksforthat.co.uk) and, to change where enquiries go, ENQUIRIES_TO.
export const config = { path: "/api/enquiries", method: "POST", rateLimit: { windowLimit: 5, windowSize: 60, aggregateBy: ["ip", "domain"] } };
const esc = (s) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`), line = (v) => String(v ?? "").replace(/\s+/g, " ").trim();
// The page sends its answers already grouped: [{title, rows: [[question, answer]]}]. Anything of another shape is dropped, and lengths are capped.
const tidy = (list) => (Array.isArray(list) ? list : []).slice(0, 20).map((s) => ({ title: line(s?.title).slice(0, 120), rows: (Array.isArray(s?.rows) ? s.rows : []).slice(0, 40).filter(Array.isArray).map(([k, v]) => [line(k).slice(0, 160), String(v ?? "").trim().slice(0, 3000)]).filter(([k, v]) => k && v) })).filter((s) => s.title && s.rows.length);
const page = (head, sections) => `<!doctype html><html><body style="margin:0;padding:24px 16px;background:#f3f1ea;font:16px/1.5 Arial,sans-serif;color:#1d1f1a"><div style="max-width:640px;margin:0 auto;padding:24px;background:#fff"><p style="margin:0 0 8px">${esc(head)}</p>` + sections.map((s) => `<h2 style="margin:28px 0 6px;font-size:18px;line-height:1.3">${esc(s.title)}</h2><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse">` + s.rows.map(([k, v]) => `<tr><td style="width:40%;padding:8px 12px 8px 0;border-top:1px solid #dcd9cf;vertical-align:top;color:#5c5f54">${esc(k)}</td><td style="padding:8px 0;border-top:1px solid #dcd9cf;vertical-align:top;font-weight:bold">${esc(v).replace(/\n/g, "<br>")}</td></tr>`).join("") + "</table>").join("") + "</div></body></html>";
// The visitor's reply has fixed wording: nothing typed into the form is repeated, so the form can't be used to send a stranger someone's text.
const THANKS = {
  en: {
    voucher: ["Your voucher request is with Tanks-Alot", "Thanks for your voucher request.\n\nWe have passed it to Tanks-Alot, who sell the vouchers. They will contact you to take payment.\n\nReply to this email to reach them, or call 01295 768400.\n\nTanks For That\nPartner of Tanks-Alot"],
    enquiry: ["Your enquiry is with Tanks-Alot", "Thanks for getting in touch through Tanks For That.\n\nWe have passed your enquiry to Tanks-Alot, who run the vehicles. They will email your quote, usually within a working day.\n\nThis is not a booking yet. Nothing is reserved until Tanks-Alot confirm it.\n\nReply to this email to reach them, or call 01295 768400.\n\nTanks For That\nPartner of Tanks-Alot"],
  },
  zh: {
    voucher: ["你的礼品券申请已转给 Tanks-Alot", "感谢你订购礼品券。\n\n我们已把申请转给负责销售的 Tanks-Alot，他们会联系你付款。\n\n直接回复此邮件即可联系他们，或致电 +44 1295 768400。\n\nTanks For That\nTanks-Alot 合作伙伴"],
    enquiry: ["你的咨询已转给 Tanks-Alot", "感谢你通过 Tanks For That 联系我们。\n\n我们已把你的咨询转给负责车辆的 Tanks-Alot，他们会通过邮件发送报价，通常在一个工作日内。\n\n这还不是预订。在 Tanks-Alot 确认之前，不会保留任何名额或车辆。\n\n直接回复此邮件即可联系他们，或致电 +44 1295 768400。\n\nTanks For That\nTanks-Alot 合作伙伴"],
  },
};
const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
const MAIL = /^[^\s@,;:<>"().]+(\.[^\s@,;:<>"().]+)*@[^\s@,;:<>"().]+(\.[^\s@,;:<>"().]+)*\.[^\s@,;:<>"().]{2,}$/;   // the same rule as the form
export default async (req, context) => { try { return await handle(req, context) } catch { return json(400, {}) } };
async function handle(req, context) {
  const { RESEND_API_KEY: key, MAIL_FROM: from, ENQUIRIES_TO: to = "info@tanks-alot.co.uk" } = process.env;
  if (req.method !== "POST") return json(405, {});
  const origin = req.headers.get("origin");
  if (origin === "null") return json(403, {});
  if (origin && new URL(origin).host !== new URL(req.url).host) return json(403, {});
  let d; try { const t = await req.text(); if (t.length > 40000) return json(413, {}); d = JSON.parse(t) } catch { return json(400, {}) }
  const name = line(d?.customerName).slice(0, 120), email = line(d?.customerEmail);
  if (!name || email.length > 200 || !MAIL.test(email)) return json(400, {});
  if (!key || !from) { console.error("email settings missing"); return json(503, {}) }
  const send = async (m) => { try { const r = await fetch("https://api.resend.com/emails", { method: "POST", signal: AbortSignal.timeout(8000), headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" }, body: JSON.stringify({ from: `Tanks For That <${from}>`, ...m }) }); if (!r.ok) console.error("email refused", r.status); return r.ok } catch { console.error("email service not reached"); return false } };
  const ref = "TFT-" + crypto.randomUUID().slice(0, 6).toUpperCase(), voucher = d.source === "voucher";
  let sections = tidy(d.sections);
  if (!sections.length) sections = tidy([{ title: "Customer", rows: [["Name", name], ["Email", email], ["Phone", line(d.customerPhone)]] }, { title: "Enquiry", rows: [["Type", line(d.eventType)], ["Date", line(d.preferredDate)], ["Place", line(d.location)], ["People", line(d.guestCount)], ["Details", d.message]] }]);
  const head = `Introduced by Tanks For That, reference ${ref}. Reply to this email to answer the customer.`, about = line(d.subject).slice(0, 160) || (voucher ? "Voucher request" : "Enquiry");
  const text = [head, ...sections.map((s) => s.title.toUpperCase() + "\n" + s.rows.map((r) => r.join(": ")).join("\n"))].join("\n\n");
  if (!(await send({ to: [to], reply_to: email, subject: `${about} (${ref})`, text, html: page(head, sections) }))) return json(502, {});
  // the visitor's copy must not hold up the answer: Tanks-Alot already have the enquiry
  const [subject, body] = THANKS[d.lang === "zh" ? "zh" : "en"][voucher ? "voucher" : "enquiry"], thanks = send({ to: [email], reply_to: to, subject, text: body });
  context?.waitUntil ? context.waitUntil(thanks) : await thanks;
  return json(201, { id: 1 });
}
