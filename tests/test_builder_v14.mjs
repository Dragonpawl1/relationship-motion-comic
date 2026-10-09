import assert from "node:assert/strict";
import { prepareRenderPayload, SEQUENCE_GEOMETRY, TEMPLATE_VERSION, validateSequenceGeometry } from "../supabase/functions/build-render-payload/builder.ts";

const references = ["ref_moki_standard_v2", "ref_luma_standard_v2", "ref_couple_scale_v2"];
const character = (id, visual_presence) => ({
  character_id: id,
  visual_presence,
  screen_position: id === "cat_moki_01" ? "left" : "right",
  pose: "standing",
  expression: "soft_smile",
  gaze_target: id === "cat_moki_01" ? "luma" : "moki",
});
const scene = (number, fn, action) => ({
  scene_id: `scene_${number}`,
  scene_number: number,
  function: fn,
  duration_seconds: 4,
  canonical_reference_ids: references,
  characters: [
    character("cat_moki_01", number === 2 ? "off_screen" : "on_screen"),
    character("fox_luma_01", number === 1 ? "off_screen" : "on_screen"),
  ],
  dialogue: [{ speaker_character_id: number === 2 ? "fox_luma_01" : "cat_moki_01", text: "Home is better together.", delivery: "warm", mode: "speech", bubble_anchor: number === 2 ? "upper_right" : "upper_left", bubble_order: 1 }],
  motion: { type: "static_hold", direction: "none", intensity: "very_subtle" },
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
  scene_assets: [],
  development_visibility: "manual_review_without_publishing",
  render_revision: 8,
  background_audio: {
    enabled: true,
    music_mode: "ORIGINAL_SAFE",
    asset_id: "music:v5:soft-lofi-piano-mastered-cc0",
    asset_status: "approved",
    storage_bucket: "audio-private",
    storage_path: "music/v5/soft-lofi-piano-mastered-cc0.mp3",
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

const testSigner = async (bucket, path) =>
  `https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/sign/${bucket}/${path}?token=test`;

const result = await prepareRenderPayload(request, testSigner);
assert.equal(result.ok, true);
assert.equal(result.template_version, TEMPLATE_VERSION);
assert.equal(result.movie.width, 1080);
assert.equal(result.movie.height, 1920);
assert.equal(result.movie.fps, 30);
assert.equal(result.movie.scenes.length, 3);
assert.equal(result.movie.elements.length, 1);
assert.equal(result.movie.elements[0].volume, 0.8);
for (const [index, rendered] of result.movie.scenes.entries()) {
  assert.equal(rendered.duration, 4);
  const background = rendered.elements.filter((entry) => entry.type === "image" && entry["z-index"] === 0);
  const motion = rendered.elements.filter((entry) => entry.type === "video" && entry["z-index"] === 5);
  assert.equal(background.length, 1, `scene ${index + 1} background`);
  assert.match(rendered.comment, /background_plate:/);
  assert.equal(motion.length, 1, `scene ${index + 1} motion`);
  assert.deepEqual(motion[0]["chroma-key"], { color: "#00B140", similarity: 0.18, blend: 0.06 });
  assert.equal(motion[0].loop, undefined);
  assert.match(motion[0].src, index === 0 ? /\/motion\/v6\// : /\/motion\/v7\//);
  assert.equal(motion[0].volume, 0);
  assert.equal(result.render_input.story.scenes[index].motion_beats.length, 1);
  assert.equal(rendered.elements.filter((entry) => entry.id?.endsWith("_shape")).length, 0);
  const bubbles = rendered.elements.filter((entry) => /^scene_\d+_bubble_\d+$/.test(entry.id ?? ""));
  assert.equal(bubbles.length, 1);
  assert.equal(bubbles[0].type, "html");
  assert.match(bubbles[0].html, /data-moki-luma-bubble='speech-v4'/);
  assert.match(bubbles[0].html, /data-speaker-id=/);
  assert.match(bubbles[0].html, /data-tail-target-x=/);
  assert.match(bubbles[0].html, /data-tail-target-y=/);
  assert.match(bubbles[0].html, /fill='#FFFFFF'/);
  assert.match(bubbles[0].html, /stroke='#111111'/);
}

const originalX = SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.x;
SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.x = 0;
assert.throws(() => validateSequenceGeometry("moki_walk"), /CHARACTER_OUT_OF_SAFE_FRAME/);
SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.x = originalX;

const originalScale = SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.scale;
SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.scale = 1.2;
assert.throws(() => validateSequenceGeometry("moki_walk"), /UNEXPECTED_SCALE_CHANGE/);
SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.scale = originalScale;

const originalAnchor = SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.anchor_x;
SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.anchor_x = 1.2;
assert.throws(() => validateSequenceGeometry("moki_walk"), /INVALID_ANCHOR/);
SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.anchor_x = originalAnchor;

await assert.rejects(
  prepareRenderPayload({ ...request, development_visibility: "unlisted" }, testSigner),
  /PUBLIC_VISIBILITY_FORBIDDEN/,
);

const mismatchedMotion = structuredClone(request);
mismatchedMotion.sprite_motion.sequence_by_scene.scene_1 = "luma_wait_wave";
await assert.rejects(prepareRenderPayload(mismatchedMotion, testSigner), /scene_1: MOTION_ACTION_MISMATCH/);

const wrongSpeaker = structuredClone(request);
wrongSpeaker.story.scenes[0].dialogue[0].speaker_character_id = "fox_luma_01";
await assert.rejects(prepareRenderPayload(wrongSpeaker, testSigner), /DIALOGUE_SPEAKER_NOT_ON_SCREEN/);

console.log("builder-v21 geometry/30fps/private-assets: PASS");
