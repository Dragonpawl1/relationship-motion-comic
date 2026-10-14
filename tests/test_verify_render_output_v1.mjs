import assert from "node:assert/strict";
import { inspectMp4VideoTiming } from "../supabase/functions/verify-render-output-v1/mp4.ts";
import fs from "node:fs";

const u32 = (value) => Buffer.from([
  (value >>> 24) & 255,
  (value >>> 16) & 255,
  (value >>> 8) & 255,
  value & 255,
]);
const box = (type, ...parts) => {
  const payload = Buffer.concat(parts);
  return Buffer.concat([u32(payload.length + 8), Buffer.from(type, "ascii"), payload]);
};
const fullBox = (type, ...parts) => box(type, Buffer.alloc(4), ...parts);

function fixture(fps, seconds) {
  const timescale = 90_000;
  const sampleCount = fps * seconds;
  const delta = timescale / fps;
  const mdhd = fullBox("mdhd", Buffer.alloc(8), u32(timescale), u32(timescale * seconds), Buffer.alloc(4));
  const hdlr = fullBox("hdlr", Buffer.alloc(4), Buffer.from("vide", "ascii"), Buffer.alloc(12));
  const stts = fullBox("stts", u32(1), u32(sampleCount), u32(delta));
  const stbl = box("stbl", stts);
  const minf = box("minf", stbl);
  const mdia = box("mdia", mdhd, hdlr, minf);
  const trak = box("trak", mdia);
  return box("moov", trak);
}

for (const fps of [60]) {
  const timing = inspectMp4VideoTiming(fixture(fps, 12));
  assert.equal(timing.fps, fps);
  assert.equal(timing.durationSeconds, 12);
  assert.equal(timing.sampleCount, fps * 12);
}

assert.equal(inspectMp4VideoTiming(fixture(25, 12)).fps, 25);
assert.throws(() => inspectMp4VideoTiming(new Uint8Array([0, 0, 0, 8, 102, 116, 121, 112])), /MP4_MOOV_MISSING/);

const verifierSource = fs.readFileSync(
  new URL("../supabase/functions/verify-render-output-v1/index.ts", import.meta.url),
  "utf8",
);
assert.match(verifierSource, /const REQUIRED_OUTPUT_FPS = 60;/);
assert.match(verifierSource, /value\.length !== 1/);
assert.doesNotMatch(verifierSource, /entry !== 30/);
assert.match(verifierSource, /return response\(200, \{ ok: false, error_code: \"RENDER_FPS_INVALID\"/);
assert.doesNotMatch(verifierSource, /response\(422, \{ ok: false, error_code: error\.code \}\)/);

console.log("verify-render-output-v1 mp4 timing: PASS");
