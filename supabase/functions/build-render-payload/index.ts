import { createClient } from "npm:@supabase/supabase-js@2.57.4";
import { prepareRenderPayload, RenderContractError, type JsonObject } from "./builder.ts";

const JSON_HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "no-store",
};

function response(status: number, body: JsonObject): Response {
  return new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });
}

function constantTimeEqual(left: string, right: string): boolean {
  if (left.length !== right.length || left.length === 0) return false;
  let difference = 0;
  for (let index = 0; index < left.length; index += 1) {
    difference |= left.charCodeAt(index) ^ right.charCodeAt(index);
  }
  return difference === 0;
}

function backendSecretFromApiKey(request: Request): boolean {
  const apiKey = request.headers.get("apikey") ?? "";
  if (!apiKey) return false;

  const allowedKeys: string[] = [];
  const secretKeysJson = Deno.env.get("SUPABASE_SECRET_KEYS") ?? "{}";
  try {
    const parsed = JSON.parse(secretKeysJson) as Record<string, unknown>;
    for (const value of Object.values(parsed)) {
      if (typeof value === "string" && value.startsWith("sb_secret_")) allowedKeys.push(value);
    }
  } catch {
    return false;
  }

  const legacyServiceRoleKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (legacyServiceRoleKey) allowedKeys.push(legacyServiceRoleKey);

  return allowedKeys.some((candidate) => constantTimeEqual(apiKey, candidate));
}

async function signPrivateAssetUrl(bucket: string, path: string, expiresInSeconds: number): Promise<string> {
  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (!supabaseUrl || !serviceKey) throw new RenderContractError("PRIVATE_ASSET_SIGNER_CONFIGURATION_MISSING");
  const client = createClient(supabaseUrl, serviceKey, { auth: { persistSession: false, autoRefreshToken: false } });
  const { data, error } = await client.storage.from(bucket).createSignedUrl(path, expiresInSeconds);
  if (error || !data?.signedUrl) throw new RenderContractError("PRIVATE_ASSET_SIGNING_FAILED");
  return data.signedUrl;
}

Deno.serve(async (request: Request) => {
  if (request.method === "GET" || request.method === "HEAD") {
    // The former public /sfx/moki_luma_v1 endpoint served unreviewed
    // oscillator/noise effects. Returning 410 prevents cached or legacy
    // payloads from treating those files as approved Foley.
    return response(410, { ok: false, error_code: "LEGACY_SOUND_LIBRARY_QUARANTINED" });
  }
  if (request.method !== "POST") return response(405, { ok: false, error_code: "METHOD_NOT_ALLOWED" });
  if (!backendSecretFromApiKey(request)) return response(403, { ok: false, error_code: "BACKEND_SECRET_REQUIRED" });
  const contentLength = Number(request.headers.get("content-length") ?? "0");
  if (Number.isFinite(contentLength) && contentLength > 1_000_000) return response(413, { ok: false, error_code: "REQUEST_TOO_LARGE" });
  try {
    const body = await request.json();
    if (!body || typeof body !== "object" || Array.isArray(body)) {
      return response(400, { ok: false, error_code: "REQUEST_OBJECT_REQUIRED" });
    }
    return response(200, await prepareRenderPayload(body as JsonObject, signPrivateAssetUrl));
  } catch (error) {
    if (error instanceof RenderContractError) {
      console.error("build-render-payload contract", error.code);
      return response(422, { ok: false, error_code: error.code, message: error.code });
    }
    if (error instanceof SyntaxError) return response(400, { ok: false, error_code: "INVALID_JSON" });
    console.error("build-render-payload failed", error instanceof Error ? error.name : "UnknownError");
    return response(500, { ok: false, error_code: "INTERNAL_ERROR" });
  }
});
