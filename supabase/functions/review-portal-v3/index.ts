type Row = Record<string, unknown>;

const SUPABASE_URL = Deno.env.get("SUPABASE_URL") ?? "";
const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "";
const JSON_HEADERS = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" };
const HTML_HEADERS = {
  "content-type": "text/html; charset=utf-8",
  "cache-control": "no-store",
  "x-frame-options": "DENY",
  "content-security-policy": "default-src 'none'; media-src https:; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'",
};
const QA_CHECKS: Array<[string, string]> = [
  ["technical_dimensions", "Format ist 1080 × 1920 und vollständig sichtbar"],
  ["technical_duration", "Länge liegt zwischen 5 und 20 Sekunden"],
  ["visual_character_consistency", "Moki und Luma entsprechen ihren festen Charaktervorlagen"],
  ["visual_background_present", "Jede Szene hat einen passenden, ruhigen Hintergrund"],
  ["visual_motion_continuity", "Bewegungen sind flüssig, ohne Sprünge oder abgeschnittene Körperteile"],
  ["visual_bubble_standard", "Sprech- und Denkblasen entsprechen dem festen Comic-Standard"],
  ["audio_foley_sync", "Foley passt sichtbar und zeitlich zu den Aktionen"],
  ["audio_music_present", "Leise Hintergrundmusik ist vorhanden und passend"],
  ["audio_no_clipping", "Kein Knacken, Übersteuern oder störender Lautstärkesprung"],
  ["private_visibility", "Freigabe gilt nur für TikTok SELF_ONLY und YouTube privat"],
];
const encoder = new TextEncoder();

function escapeHtml(value: unknown): string {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[character]!));
}

function hex(bytes: Uint8Array): string {
  return [...bytes].map((value) => value.toString(16).padStart(2, "0")).join("");
}

async function hash(value: string): Promise<string> {
  return hex(new Uint8Array(await crypto.subtle.digest("SHA-256", encoder.encode(value))));
}

function randomToken(): string {
  const bytes = new Uint8Array(32);
  crypto.getRandomValues(bytes);
  return btoa(String.fromCharCode(...bytes)).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}

function constantTimeEqual(left: string, right: string): boolean {
  if (!left || left.length !== right.length) return false;
  let difference = 0;
  for (let index = 0; index < left.length; index += 1) difference |= left.charCodeAt(index) ^ right.charCodeAt(index);
  return difference === 0;
}

function backendSecrets(): string[] {
  const values: string[] = [];
  try {
    const parsed = JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") ?? "{}") as Record<string, unknown>;
    for (const value of Object.values(parsed)) if (typeof value === "string") values.push(value);
  } catch {
    // A malformed optional secret list does not weaken the service-role check.
  }
  values.push(SERVICE_KEY, Deno.env.get("SUPABASE_SECRET_KEY") ?? "");
  return values.map((value) => value.trim()).filter((value) => value.length > 20);
}

function isBackendRequest(request: Request): boolean {
  const authorization = request.headers.get("authorization") ?? "";
  const presented = request.headers.get("apikey") ?? (authorization.startsWith("Bearer ") ? authorization.slice(7) : "");
  return presented.length > 20 && backendSecrets().some((candidate) => constantTimeEqual(presented, candidate));
}

async function api(path: string, init: RequestInit = {}): Promise<unknown> {
  const headers = new Headers(init.headers);
  headers.set("apikey", SERVICE_KEY);
  headers.set("authorization", `Bearer ${SERVICE_KEY}`);
  if (init.body) headers.set("content-type", "application/json");
  const response = await fetch(SUPABASE_URL + path, { ...init, headers });
  const text = await response.text();
  let data: unknown = text;
  try { data = text ? JSON.parse(text) : null; } catch { /* keep text */ }
  if (!response.ok) throw new Error(`SUPABASE_API_${response.status}`);
  return data;
}

async function one(table: string, query: string): Promise<Row | null> {
  return ((await api(`/rest/v1/${table}?${query}`)) as Row[])?.[0] ?? null;
}

function page(title: string, body: string): string {
  return `<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${escapeHtml(title)}</title><style>
  body{margin:0;background:#0b1220;color:#f7f8fb;font:16px system-ui,sans-serif}.wrap{max-width:680px;margin:auto;padding:24px}.card{background:#151f31;border:1px solid #2b3952;border-radius:16px;padding:20px}video{width:100%;border-radius:12px;background:#000}h1{font-size:24px;margin:0 0 8px}.sub{color:#b9c4d6;margin:0 0 18px}.checklist{display:grid;gap:9px;margin:18px 0}.check{display:flex;gap:10px;align-items:flex-start;background:#0e1829;padding:10px;border-radius:9px}.check input{margin-top:3px;transform:scale(1.2)}.actions{display:grid;gap:10px;margin-top:18px}button{padding:13px;border:0;border-radius:10px;font-weight:700}.ok{background:#48d597}.change{background:#ffc85a}.reject{background:#ff7272}textarea{box-sizing:border-box;width:100%;min-height:90px;margin-top:14px;padding:10px;border-radius:10px;background:#0c1524;color:#fff;border:1px solid #35445e}small{color:#8fa0b9}
  </style></head><body><main class="wrap"><section class="card">${body}</section></main></body></html>`;
}

async function validAccess(raw: string): Promise<boolean> {
  const tokenHash = await hash(raw);
  const row = await one("reviewer_access_tokens", `token_hash=eq.${tokenHash}&revoked_at=is.null&expires_at=gt.${encodeURIComponent(new Date().toISOString())}&select=reviewer_access_token_id&limit=1`);
  if (row) await api(`/rest/v1/reviewer_access_tokens?reviewer_access_token_id=eq.${row.reviewer_access_token_id}`, { method: "PATCH", body: JSON.stringify({ last_used_at: new Date().toISOString() }) });
  return Boolean(row);
}

async function reviewData(outputId?: string): Promise<{ output: Row; story: Row | null; video: string } | null> {
  let output: Row | null = null;
  let story: Row | null = null;
  if (outputId) output = await one("render_outputs", `render_output_id=eq.${outputId}&status=in.(qa_passed,selected)&select=render_output_id,story_id,asset_id,status&limit=1`);
  else {
    story = await one("stories", "status=eq.pending_review&select=story_id,title,logline&order=created_at.desc&limit=1");
    if (story) output = await one("render_outputs", `story_id=eq.${encodeURIComponent(String(story.story_id))}&status=in.(qa_passed,selected)&select=render_output_id,story_id,asset_id,status&order=created_at.desc&limit=1`);
  }
  if (!output) return null;
  if (!story) story = await one("stories", `story_id=eq.${encodeURIComponent(String(output.story_id))}&select=story_id,title,logline&limit=1`);
  const asset = await one("assets", `asset_id=eq.${output.asset_id}&select=public_url&limit=1`);
  const video = String(asset?.public_url ?? "");
  if (!video.startsWith("https://")) throw new Error("VIDEO_URL_INVALID");
  return { output, story, video };
}

function renderReview(data: { output: Row; story: Row | null; video: string }, hidden: string): string {
  const checks = QA_CHECKS.map(([name, label]) => `<label class="check"><input type="checkbox" name="${name}" value="true"><span>${escapeHtml(label)}</span></label>`).join("");
  return `<h1>${escapeHtml(data.story?.title ?? "Moki & Luma")}</h1><p class="sub">${escapeHtml(data.story?.logline ?? "Tägliches privates Review")}</p><video controls preload="metadata" src="${escapeHtml(data.video)}"></video><form method="post">${hidden}<input type="hidden" name="output_id" value="${escapeHtml(data.output.render_output_id)}"><div class="checklist"><strong>Finale Qualitätsfreigabe</strong>${checks}</div><textarea name="notes" maxlength="2000" placeholder="Optional: Änderungswünsche"></textarea><div class="actions"><button class="ok" name="decision" value="approved_private_test">Geprüft – privat einplanen</button><button class="change" name="decision" value="changes_required">Änderungen anfordern</button><button class="reject" name="decision" value="rejected">Ablehnen</button></div></form><p><small>Ohne vollständige Checkliste und Freigabe wird nichts gepostet.</small></p>`;
}

async function issueLink(renderOutputId: string): Promise<Row> {
  const raw = randomToken();
  const expiresAt = new Date(Date.now() + 7 * 86_400_000).toISOString();
  const made = await api("/rest/v1/rpc/create_review_link_v1", { method: "POST", body: JSON.stringify({ p_render_output_id: renderOutputId, p_token_hash: await hash(raw), p_expires_at: expiresAt }) });
  return { ok: true, review_url: `${SUPABASE_URL}/functions/v1/review-portal?token=${raw}`, expires_at: expiresAt, made };
}

Deno.serve(async (request) => {
  try {
    const url = new URL(request.url);
    if (request.method === "POST" && url.pathname.endsWith("/issue")) {
      if (!isBackendRequest(request)) return new Response(JSON.stringify({ ok: false, error_code: "BACKEND_SECRET_REQUIRED" }), { status: 403, headers: JSON_HEADERS });
      const body = await request.json();
      return new Response(JSON.stringify(await issueLink(String(body?.render_output_id ?? ""))), { headers: JSON_HEADERS });
    }
    if (request.method === "GET") {
      const access = url.searchParams.get("access") ?? "";
      if (access) {
        if (!await validAccess(access)) return new Response(page("Kein Zugriff", "<h1>Zugriff abgelaufen.</h1>"), { status: 403, headers: HTML_HEADERS });
        const data = await reviewData();
        if (!data) return new Response(page("Keine Review", "<h1>Heute wartet noch kein Video auf deine Freigabe.</h1>"), { headers: HTML_HEADERS });
        return new Response(page("Moki & Luma Review", renderReview(data, `<input type="hidden" name="access" value="${escapeHtml(access)}">`)), { headers: HTML_HEADERS });
      }
      const raw = url.searchParams.get("token") ?? "";
      const link = await one("review_links", `token_hash=eq.${await hash(raw)}&consumed_at=is.null&revoked_at=is.null&select=review_link_id,render_output_id,expires_at&limit=1`);
      if (!link || new Date(String(link.expires_at)).getTime() <= Date.now()) return new Response(page("Link abgelaufen", "<h1>Dieser Review-Link ist nicht mehr aktiv.</h1>"), { status: 410, headers: HTML_HEADERS });
      const data = await reviewData(String(link.render_output_id));
      if (!data) return new Response(page("Nicht bereit", "<h1>Das Video ist nicht reviewbereit.</h1>"), { status: 409, headers: HTML_HEADERS });
      return new Response(page("Moki & Luma Review", renderReview(data, `<input type="hidden" name="token" value="${escapeHtml(raw)}"><input type="hidden" name="review_link_id" value="${escapeHtml(link.review_link_id)}">`)), { headers: HTML_HEADERS });
    }
    if (request.method === "POST") {
      const form = await request.formData();
      const decision = String(form.get("decision") ?? "");
      const notes = String(form.get("notes") ?? "").slice(0, 2000);
      if (!["approved_private_test", "changes_required", "rejected"].includes(decision)) throw new Error("DECISION_INVALID");
      let reviewLinkId = String(form.get("review_link_id") ?? "");
      const access = String(form.get("access") ?? "");
      const outputId = String(form.get("output_id") ?? "");
      if (access) {
        if (!await validAccess(access)) return new Response(page("Kein Zugriff", "<h1>Zugriff abgelaufen.</h1>"), { status: 403, headers: HTML_HEADERS });
        const temporary = await issueLink(outputId);
        reviewLinkId = String((temporary.made as Row)?.review_link_id ?? "");
      }
      if (decision === "approved_private_test") {
        const qaSummary: Row = { review_stage: "human_final_review" };
        const missing: string[] = [];
        for (const [name] of QA_CHECKS) {
          qaSummary[name] = form.get(name) === "true";
          if (qaSummary[name] !== true) missing.push(name);
        }
        if (missing.length) return new Response(page("Checkliste unvollständig", `<h1>Bitte alle Prüfpunkte bestätigen.</h1><p class="sub">Es wurde nichts eingeplant.</p>`), { status: 422, headers: HTML_HEADERS });
        await api("/rest/v1/rpc/mark_render_output_qa_v1", { method: "POST", body: JSON.stringify({ p_render_output_id: outputId, p_passed: true, p_qa_summary: qaSummary }) });
      }
      await api("/rest/v1/rpc/submit_review_decision_v1", { method: "POST", body: JSON.stringify({ p_review_link_id: reviewLinkId, p_decision: decision, p_notes: notes || null }) });
      const message = decision === "approved_private_test" ? "Qualität bestätigt. Das Video ist ausschließlich für private Uploads eingeplant." : decision === "changes_required" ? "Änderungen gespeichert. Es erfolgt kein Upload." : "Video abgelehnt. Es erfolgt kein Upload.";
      return new Response(page("Gespeichert", `<h1>${escapeHtml(message)}</h1>`), { headers: HTML_HEADERS });
    }
    return new Response(JSON.stringify({ ok: false, error_code: "METHOD_NOT_ALLOWED" }), { status: 405, headers: JSON_HEADERS });
  } catch (error) {
    console.error("review-portal", error instanceof Error ? error.message : "unknown");
    return new Response(JSON.stringify({ ok: false, error_code: "INTERNAL_ERROR" }), { status: 500, headers: JSON_HEADERS });
  }
});
