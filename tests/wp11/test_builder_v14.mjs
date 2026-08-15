import assert from "node:assert/strict";
import { prepareRenderPayload, TEMPLATE_VERSION } from "../edge_v12/builder.ts";

const references = ["ref_moki_standard_v2", "ref_luma_standard_v2", "ref_couple_scale_v2"];
const characters = [
  { character_id: "cat_moki_01", visual_presence: "on_screen", screen_position: "left", pose: "standing", expression: "soft_smile", gaze_target: "luma" },
  { character_id: "fox_luma_01", visual_presence: "on_screen", screen_position: "right", pose: "standing", expression: "affectionate", gaze_target: "moki" },
];
const scene = (number, fn, action) => ({
  scene_id: `scene_${number}`,
  scene_number: number,
  function: fn,
  duration_seconds: 4,
  canonical_reference_ids: references,
  characters,
  dialogue: [{ speaker_character_id: number === 2 ? "fox_luma_01" : "cat_moki_01", text: "Home is better together.", delivery: "warm", mode: "speech", bubble_anchor: number === 2 ? "upper_right" : "upper_left", bubble_order: 1 }],
  motion: { type: "static_hold", direction: "none", intensity: "very_subtle" },
  motion_beats: [{ motion_beat_id: `scene_${number}_motion`, action, start_seconds: 0, duration_seconds: 4, repeat_count: action === "walk_cycle" ? 4 : 1, continuous: true }],
  transition_out: number === 3 ? "fade" : "crossfade",
});

const story = {
  schema_version: "1.0",
  story_id: "story_builder_v14_test",
  status: "generated",
  language: "en",
  positive_ending: true,
  scene_count: 3,
  duration_seconds: 12,
  content_mode: "evergreen",
  canonical_system: { style_id: "plain_chubby_comic_v2", character_ids: ["cat_moki_01", "fox_luma_01"], reference_ids: references, character_freeze: "active" },
  production_constraints: { width_px: 1080, height_px: 1920, aspect_ratio: "9:16", embedded_text_forbidden: true },
  scenes: [scene(1, "setup", "walk_cycle"), scene(2, "turn", "foot_tap"), scene(3, "resolution", "hug_squeeze")],
};
const sceneAssets = [1, 2, 3].map((number) => ({
  scene_id: `scene_${number}`,
  asset_id: `asset_${number}`,
  asset_status: "approved",
  storage_bucket: "assets-public",
  primary_image_url: `https://example.com/scene-${number}.png`,
}));
const request = {
  story,
  story_record_status: "assets_ready",
  scene_assets: sceneAssets,
  development_visibility: "manual_review_without_publishing",
  render_revision: 8,
  background_audio: {
    enabled: true,
    music_mode: "ORIGINAL_SAFE",
    asset_id: "music:soft-lofi-piano-cc0",
    asset_status: "approved",
    storage_bucket: "audio-public",
    url: "https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/public/audio-public/music/v4/soft-lofi-piano-cc0.mp3",
    volume: 0.12,
    rights_confirmed: true,
  },
  sprite_motion: {
    enabled: true,
    mode: "planar_layered_v4",
    background_mode: "scene_plate_v2",
    sequence_by_scene: { scene_1: "moki_walk", scene_2: "luma_wait_wave", scene_3: "couple_hug" },
    background_by_scene: { scene_1: "apartment_entrance", scene_2: "apartment_entrance", scene_3: "living_room" },
  },
  sound_cues: [],
  webhook: { strategy: "none" },
};

const result = await prepareRenderPayload(request);
assert.equal(result.ok, true);
assert.equal(result.template_version, TEMPLATE_VERSION);
assert.equal(result.movie.width, 1080);
assert.equal(result.movie.height, 1920);
assert.equal(result.movie.scenes.length, 3);
assert.equal(result.movie.elements.length, 1);
for (const [index, rendered] of result.movie.scenes.entries()) {
  assert.equal(rendered.duration, 4);
  const background = rendered.elements.filter((entry) => entry.type === "image" && entry["z-index"] === 0);
  const motion = rendered.elements.filter((entry) => entry.type === "video" && entry["z-index"] === 5);
  assert.equal(background.length, 1, `scene ${index + 1} background`);
  assert.equal(motion.length, 1, `scene ${index + 1} motion`);
  assert.deepEqual(motion[0]["chroma-key"], { color: "#00B140", similarity: 0.18, blend: 0.06 });
  assert.equal(motion[0].loop, -1);
  assert.equal(motion[0].volume, 0);
  assert.equal(rendered.elements.filter((entry) => entry.id?.endsWith("_shape")).length, 1);
  assert.equal(rendered.elements.filter((entry) => /^scene_\d+_bubble_\d+$/.test(entry.id ?? "")).length, 1);
}
console.log("builder-v14: PASS");
