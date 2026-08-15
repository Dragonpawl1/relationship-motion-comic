import assert from "node:assert/strict";
import { prepareRenderPayload } from "../edge_v12/builder.ts";

let handler;
globalThis.Deno = {
  env: { get: (name) => name === "SUPABASE_SERVICE_ROLE_KEY" ? "test-service-key" : undefined },
  serve: (candidate) => { handler = candidate; },
};
await import("../edge_apply_v4/index.ts");
assert.equal(typeof handler, "function");

const references = ["ref_moki_standard_v2", "ref_luma_standard_v2", "ref_couple_scale_v2"];
const scene = (number, fn, action) => ({
  scene_id: `scene_${number}`,
  scene_number: number,
  function: fn,
  duration_seconds: 4,
  canonical_reference_ids: references,
  characters: [
    { character_id: "cat_moki_01", visual_presence: "on_screen", screen_position: "left", pose: "standing", expression: "soft_smile", gaze_target: "luma" },
    { character_id: "fox_luma_01", visual_presence: "on_screen", screen_position: "right", pose: "standing", expression: "affectionate", gaze_target: "moki" },
  ],
  dialogue: [{ speaker_character_id: "cat_moki_01", text: "Together is home.", delivery: "warm", mode: "speech", bubble_anchor: "upper_left", bubble_order: 1 }],
  motion: { type: "static_hold", direction: "none", intensity: "very_subtle" },
  motion_beats: [{ motion_beat_id: `beat_${number}`, action, start_seconds: 0, duration_seconds: 4, repeat_count: action === "walk_cycle" ? 4 : 1, continuous: true }],
  transition_out: number === 3 ? "fade" : "crossfade",
});
const story = {
  schema_version: "1.0", story_id: "story_apply_v4_test", status: "generated", language: "en", positive_ending: true,
  scene_count: 3, duration_seconds: 12,
  canonical_system: { style_id: "plain_chubby_comic_v2", character_ids: ["cat_moki_01", "fox_luma_01"], reference_ids: references, character_freeze: "active" },
  production_constraints: { width_px: 1080, height_px: 1920, aspect_ratio: "9:16", embedded_text_forbidden: true },
  scenes: [scene(1, "setup", "walk_cycle"), scene(2, "turn", "foot_tap"), scene(3, "resolution", "hug_squeeze")],
};
const base = await prepareRenderPayload({
  story, story_record_status: "assets_ready", development_visibility: "manual_review_without_publishing", render_revision: 8,
  scene_assets: [1, 2, 3].map((number) => ({ scene_id: `scene_${number}`, asset_id: `asset_${number}`, asset_status: "approved", storage_bucket: "assets-public", primary_image_url: `https://example.com/${number}.png` })),
  background_audio: { enabled: true, music_mode: "ORIGINAL_SAFE", asset_id: "music-v4", asset_status: "approved", storage_bucket: "audio-public", url: "https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/public/audio-public/music/v4/soft-lofi-piano-cc0.mp3", volume: 0.12, rights_confirmed: true },
  sprite_motion: { enabled: true, mode: "planar_layered_v4", background_mode: "scene_plate_v2", sequence_by_scene: { scene_1: "moki_walk", scene_2: "luma_wait_wave", scene_3: "couple_hug" }, background_by_scene: { scene_1: "apartment_entrance", scene_2: "apartment_entrance", scene_3: "living_room" } },
  sound_cues: [], webhook: { strategy: "none" },
});
const qa = [1, 2, 3].map((pass) => ({ pass_number: pass, result: "pass", semantic_match: true, realism: true, timing: true, clean_audio: true, mix_compatible: true }));
const effects = [
  { number: 1, key: "walking_soft", file: "walking-soft.mp3" },
  { number: 2, key: "waiting_foot_tap_soft", file: "walking-soft.mp3" },
  { number: 2, key: "clothing_rustle", file: "clothing-rustle.mp3" },
  { number: 3, key: "hug_fabric_soft", file: "clothing-rustle.mp3" },
].map(({ number, key, file }, index) => ({
  event_id: `test_foley_event_${index + 1}`,
  scene_id: `scene_${number}`,
  sfx_key: key,
  url: `https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/public/audio-public/foley/v4/${file}`,
  start_seconds: 0.2,
  duration_seconds: 1,
  volume: 0.3,
  qa_passes: qa,
}));
const invoke = async (body) => {
  const response = await handler(new Request("https://example.test/functions/v1/apply-production-v4", {
    method: "POST", headers: { "content-type": "application/json", apikey: "test-service-key" }, body: JSON.stringify(body),
  }));
  return { status: response.status, body: await response.json() };
};

const accepted = await invoke({ contract_version: "4.0", production_contract: "planar_layered_motion_foley_music_v4", base_movie: base.movie, sound_effects: effects });
assert.equal(accepted.status, 200);
assert.equal(accepted.body.ok, true);
assert.equal(accepted.body.movie["client-data"].foley_event_count, 4);
assert.equal(accepted.body.movie.scenes.every((item) => item.elements.some((entry) => entry.type === "audio")), true);
assert.equal(accepted.body.movie.scenes.flatMap((item) => item.elements).filter((entry) => entry.type === "audio" && entry.id !== "background_audio").every((entry) => entry.duration === 1), true);

const noFoley = await invoke({ contract_version: "4.0", production_contract: "planar_layered_motion_foley_music_v4", base_movie: base.movie, sound_effects: [] });
assert.equal(noFoley.status, 422);
assert.equal(noFoley.body.error_code, "FOLEY_EVENT_COVERAGE_INCOMPLETE");

const missingBackgroundMovie = structuredClone(base.movie);
missingBackgroundMovie.scenes[0].elements = missingBackgroundMovie.scenes[0].elements.filter((entry) => entry["z-index"] !== 0);
const noBackground = await invoke({ contract_version: "4.0", production_contract: "planar_layered_motion_foley_music_v4", base_movie: missingBackgroundMovie, sound_effects: effects });
assert.equal(noBackground.status, 422);
assert.equal(noBackground.body.error_code, "scene_1: BACKGROUND_LAYER_REQUIRED");

const wrongMotionMovie = structuredClone(base.movie);
wrongMotionMovie.scenes[0].elements.find((entry) => entry.type === "video").src = wrongMotionMovie.scenes[1].elements.find((entry) => entry.type === "video").src;
const wrongMotion = await invoke({ contract_version: "4.0", production_contract: "planar_layered_motion_foley_music_v4", base_movie: wrongMotionMovie, sound_effects: effects });
assert.equal(wrongMotion.status, 422);
assert.equal(wrongMotion.body.error_code, "scene_1: MOTION_ACTION_MISMATCH");

const tamperedBubbleMovie = structuredClone(base.movie);
tamperedBubbleMovie.scenes[0].elements.find((entry) => entry.id === "scene_1_bubble_1").settings["font-family"] = "Comic Sans MS";
const tamperedBubble = await invoke({ contract_version: "4.0", production_contract: "planar_layered_motion_foley_music_v4", base_movie: tamperedBubbleMovie, sound_effects: effects });
assert.equal(tamperedBubble.status, 422);
assert.equal(tamperedBubble.body.error_code, "scene_1: BUBBLE_TEXT_STYLE_INVALID");

const incompleteQa = structuredClone(effects);
incompleteQa[0].qa_passes[2].semantic_match = false;
const badQa = await invoke({ contract_version: "4.0", production_contract: "planar_layered_motion_foley_music_v4", base_movie: base.movie, sound_effects: incompleteQa });
assert.equal(badQa.status, 422);
assert.equal(badQa.body.error_code, "FOLEY_3X_QA_REQUIRED");

console.log("apply-production-v4: PASS");
