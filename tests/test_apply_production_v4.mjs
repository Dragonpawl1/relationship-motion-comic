import assert from "node:assert/strict";
import { prepareRenderPayload } from "../supabase/functions/build-render-payload/builder.ts";

let handler;
globalThis.Deno = {
  env: { get: (name) => name === "SUPABASE_SERVICE_ROLE_KEY" ? "test-service-key" : undefined },
  serve: (candidate) => { handler = candidate; },
};
const { normalizeSignedAssetUrl } = await import("../supabase/functions/apply-production-v4/index.ts");
assert.equal(typeof handler, "function");

const supabaseUrl = "https://tkpwkhxtgyksuqbdpufx.supabase.co";
const foleyPrefix = "/storage/v1/object/sign/audio-private/foley/v4/";
const relativeSignedUrl = "/storage/v1/object/sign/audio-private/foley/v4/walking-in-socks.mp3?token=test";
const storageApiRelativeSignedUrl = "/object/sign/audio-private/foley/v4/walking-in-socks.mp3?token=test";
const absoluteSignedUrl = `${supabaseUrl}${relativeSignedUrl}`;
assert.equal(normalizeSignedAssetUrl(supabaseUrl, relativeSignedUrl, foleyPrefix), absoluteSignedUrl);
assert.equal(normalizeSignedAssetUrl(supabaseUrl, storageApiRelativeSignedUrl, foleyPrefix), absoluteSignedUrl);
assert.equal(normalizeSignedAssetUrl(supabaseUrl, absoluteSignedUrl, foleyPrefix), absoluteSignedUrl);
assert.throws(
  () => normalizeSignedAssetUrl(supabaseUrl, "https://evil.example/storage/v1/object/sign/audio-private/foley/v4/walking-in-socks.mp3?token=test", foleyPrefix),
  /FOLEY_PRIVATE_SIGNING_FAILED/,
);
assert.throws(
  () => normalizeSignedAssetUrl(supabaseUrl, "/storage/v1/object/sign/audio-private/foley/v4/walking-in-socks.mp3", foleyPrefix),
  /FOLEY_PRIVATE_SIGNING_FAILED/,
);

const references = ["ref_moki_standard_v2", "ref_luma_standard_v2", "ref_couple_scale_v2"];
const scene = (number, fn, action) => ({
  scene_id: `scene_${number}`,
  scene_number: number,
  function: fn,
  duration_seconds: 4,
  canonical_reference_ids: references,
  characters: [
    { character_id: "cat_moki_01", visual_presence: number === 2 ? "off_screen" : "on_screen", screen_position: "left", pose: "standing", expression: "soft_smile", gaze_target: "luma" },
    { character_id: "fox_luma_01", visual_presence: number === 1 ? "off_screen" : "on_screen", screen_position: "right", pose: "standing", expression: "affectionate", gaze_target: "moki" },
  ],
  dialogue: [{ speaker_character_id: number === 2 ? "fox_luma_01" : "cat_moki_01", text: "Together is home.", delivery: "warm", mode: "speech", bubble_anchor: number === 2 ? "upper_right" : "upper_left", bubble_order: 1 }],
  motion: { type: "static_hold", direction: "none", intensity: "very_subtle" },
  transition_out: number === 3 ? "fade" : "crossfade",
});
const story = {
  schema_version: "1.0", story_id: "story_apply_v4_test", status: "generated", language: "en", positive_ending: true,
  scene_count: 3, duration_seconds: 12,
  archetype_id: "waiting_by_the_door",
  canonical_system: { style_id: "plain_chubby_comic_v2", character_ids: ["cat_moki_01", "fox_luma_01"], reference_ids: references, character_freeze: "active" },
  production_constraints: { width_px: 1080, height_px: 1920, aspect_ratio: "9:16", embedded_text_forbidden: true },
  scenes: [scene(1, "setup", "walk_cycle"), scene(2, "turn", "foot_tap"), scene(3, "resolution", "hug_squeeze")],
};
const testSigner = async (bucket, path) =>
  `https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/sign/${bucket}/${path}?token=test`;

const base = await prepareRenderPayload({
  story, story_record_status: "assets_ready", development_visibility: "manual_review_without_publishing", render_revision: 8,
  scene_assets: [],
  background_audio: { enabled: true, music_mode: "ORIGINAL_SAFE", asset_id: "music-v5", asset_status: "approved", storage_bucket: "audio-private", storage_path: "music/v5/soft-lofi-piano-mastered-cc0.mp3", volume: 0.12, rights_confirmed: true },
  sprite_motion: { enabled: true, mode: "planar_layered_v4", background_mode: "scene_plate_v2", sequence_by_scene: { scene_1: "moki_walk", scene_2: "luma_wait_wave", scene_3: "couple_hug" }, background_by_scene: { scene_1: "apartment_entrance", scene_2: "apartment_entrance", scene_3: "living_room" } },
  sound_cues: [], webhook: { strategy: "none" },
}, testSigner);
const qa = [1, 2, 3].map((pass) => ({ pass_number: pass, result: "pass", semantic_match: true, realism: true, timing: true, clean_audio: true, mix_compatible: true }));
const effects = [
  { number: 1, key: "walking_soft", file: "walking-soft.mp3" },
  { number: 2, key: "waiting_foot_tap_soft", file: "waiting-foot-taps-v9.mp3" },
  { number: 2, key: "clothing_rustle", file: "clothing-rustle.mp3" },
  { number: 3, key: "hug_fabric_soft", file: "clothing-rustle.mp3" },
].map(({ number, key, file }, index) => ({
  event_id: `test_foley_event_${index + 1}`,
  scene_id: `scene_${number}`,
  sfx_key: key,
  url: `https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/sign/audio-private/foley/v4/${file}?token=test`,
  start_seconds: 0.2,
  duration_seconds: 1,
  volume: ({ walking_soft: 0.24, waiting_foot_tap_soft: 0.16, clothing_rustle: 0.14, hug_fabric_soft: 0.18 })[key],
  qa_passes: qa,
}));
const invoke = async (body) => {
  const response = await handler(new Request("https://example.test/functions/v1/apply-production-v4", {
    method: "POST", headers: { "content-type": "application/json", apikey: "test-service-key" }, body: JSON.stringify(body),
  }));
  return { status: response.status, body: await response.json() };
};

const contract = { contract_version: "13.0", production_contract: "five_profile_rotation_end_to_end_60fps_private_assets_v13" };
const accepted = await invoke({ ...contract, base_movie: base.movie, sound_effects: effects });
assert.equal(accepted.status, 200);
assert.equal(accepted.body.ok, true);
assert.equal(accepted.body.movie["client-data"].foley_event_count, 4);
assert.equal(accepted.body.movie.scenes.every((item) => item.elements.some((entry) => entry.type === "audio")), true);
assert.equal(accepted.body.movie.scenes.flatMap((item) => item.elements).filter((entry) => entry.type === "audio" && entry.id !== "background_audio").every((entry) => entry.duration === 1), true);
assert.deepEqual(
  accepted.body.movie.scenes.flatMap((item) => item.elements).filter((entry) => entry.type === "audio").map((entry) => entry.volume),
  [1.2, 0.9, 1, 1.4],
);

const noFoley = await invoke({ ...contract, base_movie: base.movie, sound_effects: [] });
assert.equal(noFoley.status, 422);
assert.equal(noFoley.body.error_code, "FOLEY_EVENT_COVERAGE_INCOMPLETE");

const missingBackgroundMovie = structuredClone(base.movie);
missingBackgroundMovie.scenes[0].elements = missingBackgroundMovie.scenes[0].elements.filter((entry) => entry["z-index"] !== 0);
const noBackground = await invoke({ ...contract, base_movie: missingBackgroundMovie, sound_effects: effects });
assert.equal(noBackground.status, 422);
assert.equal(noBackground.body.error_code, "scene_1: BACKGROUND_LAYER_REQUIRED");

const wrongMotionMovie = structuredClone(base.movie);
wrongMotionMovie.scenes[0].elements.find((entry) => entry.type === "video").src =
  "https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/sign/assets-private/motion/v10/luma-wait-wave.mp4?token=test";
const wrongMotion = await invoke({ ...contract, base_movie: wrongMotionMovie, sound_effects: effects });
assert.equal(wrongMotion.status, 422);
assert.equal(wrongMotion.body.error_code, "scene_1: MOTION_ACTION_MISMATCH");

const tamperedNameMovie = structuredClone(base.movie);
tamperedNameMovie.scenes[0].elements.find((entry) => entry.id === "scene_1_dialogue_1_name").settings["background-color"] = "#FFFFFF";
const tamperedName = await invoke({ ...contract, base_movie: tamperedNameMovie, sound_effects: effects });
assert.equal(tamperedName.status, 422);
assert.equal(tamperedName.body.error_code, "scene_1: MOKI_LABEL_COLOR_INVALID");

const incompleteQa = structuredClone(effects);
incompleteQa[0].qa_passes[2].semantic_match = false;
const badQa = await invoke({ ...contract, base_movie: base.movie, sound_effects: incompleteQa });
assert.equal(badQa.status, 422);
assert.equal(badQa.body.error_code, "FOLEY_3X_QA_REQUIRED");

const invalidFpsMovie = structuredClone(base.movie);
invalidFpsMovie.fps = 25;
const invalidFps = await invoke({ ...contract, base_movie: invalidFpsMovie, sound_effects: effects });
assert.equal(invalidFps.status, 422);
assert.equal(invalidFps.body.error_code, "MOVIE_FPS_INVALID");

const invalidStaggerMovie = structuredClone(base.movie);
const lines = invalidStaggerMovie.scenes[0].elements.filter((entry) => entry.id?.startsWith("scene_1_dialogue_1_line_"));
lines[1].start = lines[0].start;
const invalidStagger = await invoke({ ...contract, base_movie: invalidStaggerMovie, sound_effects: effects });
assert.equal(invalidStagger.status, 422);
assert.equal(invalidStagger.body.error_code, "scene_1: KINETIC_DIALOGUE_STAGGER_INVALID");

const spatialOverlapMovie = structuredClone(base.movie);
const spatialLines = spatialOverlapMovie.scenes[0].elements.filter((entry) => entry.id?.startsWith("scene_1_dialogue_1_line_"));
spatialLines[1].y = Number(spatialLines[0].y) + Number(spatialLines[0].height) - 1;
const spatialOverlap = await invoke({ ...contract, base_movie: spatialOverlapMovie, sound_effects: effects });
assert.equal(spatialOverlap.status, 422);
assert.equal(spatialOverlap.body.error_code, "scene_1: KINETIC_DIALOGUE_SPATIAL_OVERLAP");

const unsafeBandMovie = structuredClone(base.movie);
const unsafeBandLine = unsafeBandMovie.scenes[0].elements.find((entry) => entry.id === "scene_1_dialogue_1_line_2");
unsafeBandLine.y = 401;
const unsafeBand = await invoke({ ...contract, base_movie: unsafeBandMovie, sound_effects: effects });
assert.equal(unsafeBand.status, 422);
assert.equal(unsafeBand.body.error_code, "scene_1: KINETIC_DIALOGUE_SAFE_BAND_EXCEEDED");

const growingSceneMovie = structuredClone(base.movie);
const sceneThreeMotion = growingSceneMovie.scenes[2].elements.find((entry) => entry.type === "video");
sceneThreeMotion.keyframes = [
  { time: 0, x: sceneThreeMotion.x, y: sceneThreeMotion.y, width: sceneThreeMotion.width, height: sceneThreeMotion.height, easing: "linear" },
  { time: 4, x: sceneThreeMotion.x, y: sceneThreeMotion.y, width: sceneThreeMotion.width + 100, height: sceneThreeMotion.height + 100, easing: "linear" },
];
const growingScene = await invoke({ ...contract, base_movie: growingSceneMovie, sound_effects: effects });
assert.equal(growingScene.status, 422);
assert.equal(growingScene.body.error_code, "scene_3: CHARACTER_SCALE_ANIMATION_FORBIDDEN");

console.log("apply-production-v13 natural60/fixed-scale/collision-free-text: PASS");
