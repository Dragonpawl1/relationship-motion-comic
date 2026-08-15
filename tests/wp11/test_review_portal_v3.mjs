import assert from "node:assert/strict";

let handler;
const calls = [];
globalThis.Deno = {
  env: { get: (name) => ({
    SUPABASE_URL: "https://project.test",
    SUPABASE_SERVICE_ROLE_KEY: "service-role-key-with-enough-length-123456",
    SUPABASE_SECRET_KEYS: "{}",
  })[name] },
  serve: (candidate) => { handler = candidate; },
};
globalThis.fetch = async (url, init = {}) => {
  const parsed = new URL(String(url));
  calls.push({ path: parsed.pathname, method: init.method ?? "GET", body: init.body ? JSON.parse(String(init.body)) : null });
  let payload = [];
  if (parsed.pathname.endsWith("/reviewer_access_tokens")) payload = [{ reviewer_access_token_id: "access-id" }];
  else if (parsed.pathname.endsWith("/stories")) payload = [{ story_id: "story-1", title: "Moki & Luma", logline: "Private review" }];
  else if (parsed.pathname.endsWith("/render_outputs")) payload = [{ render_output_id: "00000000-0000-0000-0000-000000000001", story_id: "story-1", asset_id: "asset-1", status: "qa_passed" }];
  else if (parsed.pathname.endsWith("/assets")) payload = [{ public_url: "https://cdn.test/video.mp4" }];
  else if (parsed.pathname.endsWith("/rpc/create_review_link_v1")) payload = { ok: true, review_link_id: "00000000-0000-0000-0000-000000000002" };
  else if (parsed.pathname.endsWith("/rpc/mark_render_output_qa_v1")) payload = { ok: true };
  else if (parsed.pathname.endsWith("/rpc/submit_review_decision_v1")) payload = { ok: true };
  return new Response(JSON.stringify(payload), { status: 200, headers: { "content-type": "application/json" } });
};

await import("../edge_review_v3/index.ts");
assert.equal(typeof handler, "function");

const access = "reviewer-access-token";
const getPage = await handler(new Request(`https://project.test/functions/v1/review-portal?access=${access}`));
assert.equal(getPage.status, 200);
const html = await getPage.text();
assert.match(html, /Finale Qualitätsfreigabe/);
assert.match(html, /TikTok SELF_ONLY und YouTube privat/);

const baseForm = {
  access,
  output_id: "00000000-0000-0000-0000-000000000001",
  decision: "approved_private_test",
};
const post = (fields) => handler(new Request("https://project.test/functions/v1/review-portal", {
  method: "POST",
  headers: { "content-type": "application/x-www-form-urlencoded" },
  body: new URLSearchParams(fields),
}));

const incomplete = await post(baseForm);
assert.equal(incomplete.status, 422);
assert.equal(calls.filter((call) => call.path.endsWith("/rpc/mark_render_output_qa_v1")).length, 0);
assert.equal(calls.filter((call) => call.path.endsWith("/rpc/submit_review_decision_v1")).length, 0);

const checks = {
  technical_dimensions: "true", technical_duration: "true", visual_character_consistency: "true",
  visual_background_present: "true", visual_motion_continuity: "true", visual_bubble_standard: "true",
  audio_foley_sync: "true", audio_music_present: "true", audio_no_clipping: "true", private_visibility: "true",
};
const approved = await post({ ...baseForm, ...checks });
assert.equal(approved.status, 200);
const markCalls = calls.filter((call) => call.path.endsWith("/rpc/mark_render_output_qa_v1"));
const submitCalls = calls.filter((call) => call.path.endsWith("/rpc/submit_review_decision_v1"));
assert.equal(markCalls.length, 1);
assert.equal(markCalls[0].body.p_qa_summary.review_stage, "human_final_review");
assert.equal(Object.values(markCalls[0].body.p_qa_summary).filter((value) => value === true).length, 10);
assert.equal(submitCalls.length, 1);
assert.equal(submitCalls[0].body.p_decision, "approved_private_test");

console.log("review-portal-v3: PASS");
