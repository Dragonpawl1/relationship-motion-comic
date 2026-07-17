import "jsr:@supabase/functions-js/edge-runtime.d.ts";

import { prepareRenderPayload, RenderContractError, type JsonObject } from "./builder.ts";

const JSON_HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "no-store",
};

function response(status: number, body: JsonObject): Response {
  return new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });
}

function serviceRoleFromVerifiedJwt(request: Request): boolean {
  const authorization = request.headers.get("authorization") ?? "";
  const token = authorization.startsWith("Bearer ") ? authorization.slice(7) : "";
  const parts = token.split(".");
  if (parts.length !== 3) return false;
  try {
    const base64 = parts[1].replaceAll("-", "+").replaceAll("_", "/").padEnd(Math.ceil(parts[1].length / 4) * 4, "=");
    const claims = JSON.parse(atob(base64)) as JsonObject;
    return claims.role === "service_role";
  } catch {
    return false;
  }
}

Deno.serve(async (request: Request) => {
  if (request.method !== "POST") return response(405, { ok: false, error_code: "METHOD_NOT_ALLOWED" });
  if (!serviceRoleFromVerifiedJwt(request)) return response(403, { ok: false, error_code: "SERVICE_ROLE_REQUIRED" });
  const contentLength = Number(request.headers.get("content-length") ?? "0");
  if (Number.isFinite(contentLength) && contentLength > 1_000_000) return response(413, { ok: false, error_code: "REQUEST_TOO_LARGE" });
  try {
    const body = await request.json();
    if (!body || typeof body !== "object" || Array.isArray(body)) {
      return response(400, { ok: false, error_code: "REQUEST_OBJECT_REQUIRED" });
    }
    return response(200, await prepareRenderPayload(body as JsonObject));
  } catch (error) {
    if (error instanceof RenderContractError) return response(422, { ok: false, error_code: error.code });
    if (error instanceof SyntaxError) return response(400, { ok: false, error_code: "INVALID_JSON" });
    console.error("build-render-payload failed", error instanceof Error ? error.name : "UnknownError");
    return response(500, { ok: false, error_code: "INTERNAL_ERROR" });
  }
});
