import {
  prepareRenderPayload,
  RenderContractError,
  SEQUENCE_GEOMETRY,
  TEMPLATE_VERSION,
  validateSequenceGeometry,
} from "./builder.ts";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(`ASSERT_FAILED: ${message}`);
}

async function assertRejectsMessage(action: () => Promise<unknown>, message: string): Promise<void> {
  try {
    await action();
  } catch (error) {
    if (error instanceof RenderContractError && error.message === message) return;
    throw error;
  }
  throw new Error(`ASSERT_REJECTS_FAILED: ${message}`);
}

const references = ["ref_moki_standard_v2", "ref_luma_standard_v2", "ref_couple_scale_v2"];
const character = (id: string, visualPresence: string) => ({
  character_id: id,
  visual_presence: visualPresence,
  screen_position: id === "cat_moki_01" ? "left" : "right",
  pose: "standing",
  expression: "soft_smile",
  gaze_target: id === "cat_moki_01" ? "luma" : "moki",
});
const scene = (number: number, fn: string, action: string) => ({
  scene_id: `scene_${number}`,
  scene_number: number,
  function: fn,
  duration_seconds: 4,
  canonical_reference_ids: references,
  characters: [
    character("cat_moki_01", number === 2 ? "off_screen" : "on_screen"),
    character("fox_luma_01", number === 1 ? "off_screen" : "on_screen"),
  ],
  dialogue: [{
    speaker_character_id: number === 2 ? "fox_luma_01" : "cat_moki_01",
    text: "Home is better together.",
    delivery: "warm",
    mode: "speech",
    bubble_anchor: number === 2 ? "upper_right" : "upper_left",
    bubble_order: 1,
  }],
  motion: { type: "static_hold", direction: "none", intensity: "very_subtle" },
  transition_out: number === 3 ? "fade" : "crossfade",
  action,
});

const story = {
  schema_version: "1.0",
  story_id: "story_builder_v20_test",
  status: "generated",
  language: "en",
  positive_ending: true,
  scene_count: 3,
  duration_seconds: 12,
    archetype_id: "waiting_by_the_door",
  content_mode: "evergreen",
  canonical_system: {
    style_id: "plain_chubby_comic_v2",
    character_ids: ["cat_moki_01", "fox_luma_01"],
    reference_ids: references,
    character_freeze: "active",
  },
  production_constraints: {
    width_px: 1080,
    height_px: 1920,
    aspect_ratio: "9:16",
    embedded_text_forbidden: true,
  },
  scenes: [scene(1, "setup", "walk_cycle"), scene(2, "turn", "foot_tap"), scene(3, "resolution", "hug_squeeze")],
};

const request = {
  story,
  story_record_status: "assets_ready",
  scene_assets: [],
  development_visibility: "manual_review_without_publishing",
  render_revision: 20,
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

const testSigner = async (bucket: string, path: string): Promise<string> =>
  `https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/sign/${bucket}/${path}?token=test`;

Deno.test("v35 builder emits crisp opaque 60-fps motion and lower kinetic text", async () => {
  const result = await prepareRenderPayload(structuredClone(request), testSigner);
  const movie = result.movie as Record<string, unknown>;
  const scenes = movie.scenes as Array<Record<string, unknown>>;
  assert(result.ok === true, "result is successful");
  assert(result.template_version === TEMPLATE_VERSION, "template version matches");
  assert(movie.width === 1080 && movie.height === 1920 && movie.fps === 60, "canvas and fps are fixed");
  assert(scenes.length === 3, "exactly three scenes");
  for (const rendered of scenes) {
    assert(rendered.duration === 4, "each scene lasts four seconds");
    const elements = rendered.elements as Array<Record<string, unknown>>;
    const motion = elements.filter((entry) => entry.type === "video" && entry["z-index"] === 5);
    const legacyBubbles = elements.filter((entry) =>
      entry.type === "html" || String(entry.id ?? "").includes("_bubble_") || String(entry.id ?? "").endsWith("_shape")
    );
    const names = elements.filter((entry) => /^scene_\d+_dialogue_\d+_name$/.test(String(entry.id ?? "")));
    const lines = elements.filter((entry) => /^scene_\d+_dialogue_\d+_line_[123]$/.test(String(entry.id ?? "")));
    const expectedMotionPath = "/motion/v11/";
    assert(motion.length === 1 && String(motion[0].src).includes(expectedMotionPath), "one versioned motion layer");
    assert(motion[0].volume === 0 && motion[0].loop === undefined, "motion is muted and single-play");
    assert(legacyBubbles.length === 0, "legacy speech bubbles are absent");
    assert(names.length === 1, "one speaker name label");
    assert(Number(names[0].y) === 190, "speaker label is lowered");
    assert(
      String((names[0].settings as Record<string, unknown>)["background-color"]) === (names[0].text === "LUMA" ? "#FDA3A2" : "#F8A833"),
      "speaker label uses the character palette",
    );
    assert(lines.length >= 2 && lines.length <= 3, "dialogue is split into two or three kinetic text lines");
    assert(lines.every((line, index) => Number(line.y) === 280 + index * 88), "dialogue lines are lowered together");
    assert(lines.every((line, index) => index === 0 || Number(lines[index - 1].start) < Number(line.start)), "kinetic text lines are staggered");
    const spatialLines = [...lines].sort((left, right) => Number(left.y) - Number(right.y));
    assert(spatialLines.every((line, index) => index === 0 || Number(spatialLines[index - 1].y) + Number(spatialLines[index - 1].height) <= Number(line.y)), "kinetic text boxes never overlap");
    assert(spatialLines.every((line) => Number(line.y) + Number(line.height) <= 540), "lowered kinetic text remains inside the clear top band");
  }
  const motionLayers = scenes.map((rendered) =>
    (rendered.elements as Array<Record<string, unknown>>).find((entry) => entry.type === "video" && entry["z-index"] === 5)!
  );
  assert(motionLayers.every((motion) => motion.width === 778 && motion.height === 778), "all character layers use one fixed larger scale");
  assert(motionLayers[2].keyframes === undefined, "scene 3 contains no scale or geometry animation");
});

Deno.test("v23 builder rejects unsafe geometry, visibility, motion, and speakers", async () => {
  const originalX = SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.x;
  SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.x = 0;
  try {
    validateSequenceGeometry("moki_walk");
    throw new Error("unsafe geometry accepted");
  } catch (error) {
    assert(error instanceof RenderContractError && error.message.includes("CHARACTER_OUT_OF_SAFE_FRAME"), "unsafe geometry rejected");
  } finally {
    SEQUENCE_GEOMETRY.moki_walk.characters.cat_moki_01.x = originalX;
  }
  await assertRejectsMessage(
    () => prepareRenderPayload({ ...structuredClone(request), development_visibility: "unlisted" }, testSigner),
    "PUBLIC_VISIBILITY_FORBIDDEN",
  );
  const mismatched = structuredClone(request);
  mismatched.sprite_motion.sequence_by_scene.scene_1 = "luma_wait_wave";
  await assertRejectsMessage(() => prepareRenderPayload(mismatched, testSigner), "scene_1: MOTION_ACTION_MISMATCH");
  const wrongSpeaker = structuredClone(request);
  wrongSpeaker.story.scenes[0].dialogue[0].speaker_character_id = "fox_luma_01";
  await assertRejectsMessage(() => prepareRenderPayload(wrongSpeaker, testSigner), "DIALOGUE_SPEAKER_NOT_ON_SCREEN");
});

Deno.test("v21 runtime preparation is deterministic", async () => {
  const first = await prepareRenderPayload(structuredClone(request), testSigner);
  const second = await prepareRenderPayload(structuredClone(request), testSigner);
  assert(first.render_job_id === second.render_job_id, "render job id is deterministic");
  assert(first.render_request_hash === second.render_request_hash, "request hash is deterministic");
});
