import { createClient } from "npm:@supabase/supabase-js@2.57.4";
import { inspectMp4VideoTiming } from "./mp4.ts";

type JsonObject = Record<string, unknown>;

const JSON_HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "no-store",
};
const ALLOWED_BUCKET = "renders-private";
const ALLOWED_PATH = /^stories\/story_[a-z0-9_]{6,96}\/renders\/[0-9a-f-]{36}\.mp4$/;
const MAX_VIDEO_BYTES = 25_000_000;
const REQUIRED_OUTPUT_FPS = 60;
const FPS_TOLERANCE = 0.05;
const DURATION_TOLERANCE_SECONDS = 0.1;

class VerificationError extends Error {
  constructor(readonly code: string) {
    super(code);
  }
}

function response(status: number, body: JsonObject): Response {
  return new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });
}

function constantTimeEqual(left: string, right: string): boolean {
  if (left.length !== right.length || left.length === 0) return false;
  let difference = 0;
  for (let index = 0; index < left.length; index += 1) difference |= left.charCodeAt(index) ^ right.charCodeAt(index);
  return difference === 0;
}

function backendSecretFromApiKey(request: Request): boolean {
  const apiKey = request.headers.get("apikey") ?? "";
  if (!apiKey) return false;
  const allowedKeys: string[] = [];
  try {
    const parsed = JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") ?? "{}") as Record<string, unknown>;
    for (const value of Object.values(parsed)) {
      if (typeof value === "string" && value.startsWith("sb_secret_")) allowedKeys.push(value);
    }
  } catch {
    return false;
  }
  const legacy = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (legacy) allowedKeys.push(legacy);
  return allowedKeys.some((candidate) => constantTimeEqual(apiKey, candidate));
}

function numberArray(value: unknown): number[] {
  if (!Array.isArray(value) || value.length !== 1) throw new VerificationError("EXPECTED_FPS_INVALID");
  const values = value.map(Number);
  if (values[0] !== REQUIRED_OUTPUT_FPS) throw new VerificationError("EXPECTED_FPS_INVALID");
  return values;
}

Deno.serve(async (request: Request) => {
  if (request.method !== "POST") return response(405, { ok: false, error_code: "METHOD_NOT_ALLOWED" });
  if (!backendSecretFromApiKey(request)) return response(403, { ok: false, error_code: "BACKEND_SECRET_REQUIRED" });
  try {
    const body = await request.json() as JsonObject;
    const bucket = String(body.storage_bucket ?? "");
    const path = String(body.storage_path ?? "");
    const expectedFps = numberArray(body.expected_fps);
    const expectedDuration = Number(body.expected_duration_seconds);
    if (bucket !== ALLOWED_BUCKET || !ALLOWED_PATH.test(path)) throw new VerificationError("RENDER_STORAGE_TARGET_INVALID");
    if (!Number.isFinite(expectedDuration) || expectedDuration <= 0 || expectedDuration > 60) {
      throw new VerificationError("EXPECTED_DURATION_INVALID");
    }

    const supabaseUrl = Deno.env.get("SUPABASE_URL");
    const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
    if (!supabaseUrl || !serviceKey) throw new VerificationError("STORAGE_CONFIGURATION_MISSING");
    const client = createClient(supabaseUrl, serviceKey, { auth: { persistSession: false, autoRefreshToken: false } });
    const { data, error } = await client.storage.from(bucket).download(path);
    if (error || !data) throw new VerificationError("RENDER_DOWNLOAD_FAILED");
    if (data.size < 1 || data.size > MAX_VIDEO_BYTES) throw new VerificationError("RENDER_SIZE_INVALID");

    let timing;
    try {
      timing = inspectMp4VideoTiming(await data.arrayBuffer());
    } catch {
      throw new VerificationError("RENDER_MP4_TIMING_INVALID");
    }
    const timingResult = {
      actual_fps: Number(timing.fps.toFixed(6)),
      duration_seconds: Number(timing.durationSeconds.toFixed(6)),
      sample_count: timing.sampleCount,
      timescale: timing.timescale,
      byte_size: data.size,
    };
    console.log("render-output-timing", JSON.stringify(timingResult));
    const matchedFps = expectedFps.find((candidate) => Math.abs(timing.fps - candidate) <= FPS_TOLERANCE);
    if (!matchedFps) return response(200, { ok: false, error_code: "RENDER_FPS_INVALID", ...timingResult });
    if (Math.abs(timing.durationSeconds - expectedDuration) > DURATION_TOLERANCE_SECONDS) {
      return response(200, { ok: false, error_code: "RENDER_DURATION_INVALID", ...timingResult });
    }
    return response(200, {
      ok: true,
      accepted_fps: matchedFps,
      ...timingResult,
    });
  } catch (error) {
    if (error instanceof VerificationError) return response(200, { ok: false, error_code: error.code });
    if (error instanceof SyntaxError) return response(400, { ok: false, error_code: "INVALID_JSON" });
    console.error("verify-render-output-v1 failed", error instanceof Error ? error.name : "UnknownError");
    return response(500, { ok: false, error_code: "INTERNAL_ERROR" });
  }
});

