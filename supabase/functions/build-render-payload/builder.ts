export const TEMPLATE_VERSION = "json2video_moki_luma_v24_verified_30fps";
export const CANVAS_WIDTH = 1080;
export const CANVAS_HEIGHT = 1920;
export const BACKGROUND_COLOR = "#F7F1E8";
export const OUTPUT_FPS = 30;

const PRIVATE_ASSET_SCHEME = "supabase-private://";
const ANIMATION_ASSET_ROOT = `${PRIVATE_ASSET_SCHEME}assets-private`;
const BACKGROUND_ASSET_ROOT =
  "https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/public/assets-public/motion/v2/backgrounds";
const SPRITE_SEQUENCES = new Set([
  "moki_walk",
  "luma_wait_wave",
  "couple_hug",
]);
const SPRITE_FILES: Record<string, string> = {
  moki_walk: "motion/v6/moki-walk.mp4",
  luma_wait_wave: "motion/v7/luma-wait-wave.mp4",
  couple_hug: "motion/v7/couple-hug.mp4",
};
const SPRITE_MOTION_ACTIONS: Record<string, { action: string; repeat_count: number }> = {
  moki_walk: { action: "walk_cycle", repeat_count: 4 },
  luma_wait_wave: { action: "foot_tap", repeat_count: 2 },
  couple_hug: { action: "hug_squeeze", repeat_count: 1 },
};
const RELEASED_SEQUENCE_BY_SCENE: Record<string, string> = {
  scene_1: "moki_walk",
  scene_2: "luma_wait_wave",
  scene_3: "couple_hug",
};
const BACKGROUND_PLATES = new Set([
  "apartment_entrance",
  "living_room",
  "kitchen",
]);

const BUBBLE_ASSET_ROOT =
  "https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/public/assets-public/templates/bubbles/comic_black_white_v1";

function bubbleAssetUrl(mode: "speech" | "thought", side: string): string {
  const resolvedSide = side === "right"
    ? "right"
    : mode === "thought" && side === "center"
    ? "center"
    : "left";
  return `${BUBBLE_ASSET_ROOT}/${mode}_${resolvedSide}.png?v=${TEMPLATE_VERSION}`;
}

const CANONICAL_REFERENCE_IDS = [
  "ref_moki_standard_v2",
  "ref_luma_standard_v2",
  "ref_couple_scale_v2",
];
const CHARACTER_IDS = ["cat_moki_01", "fox_luma_01"];
const ALLOWED_VISIBILITIES = new Set([
  "manual_review_without_publishing",
  "private",
]);

type NormalizedPoint = { x: number; y: number };
type CharacterGeometry = {
  x: number;
  y: number;
  scale: number;
  anchor_x: number;
  anchor_y: number;
  width: number;
  height: number;
  head_anchor: NormalizedPoint;
  body_anchor: NormalizedPoint;
};
type SequenceGeometry = {
  layer: { x: number; y: number; width: number; height: number; end_x?: number };
  characters: Record<string, CharacterGeometry>;
};

export const CHARACTER_SAFE_FRAME = Object.freeze({
  left: 0.05,
  right: 0.95,
  top: 0.04,
  bottom: 0.94,
});

// One normalized coordinate system for every released motion layer. Character
// anchors describe the stable dialogue pose; motion_steps below are derived
// from the same profile and validated before any provider request is built.
export const SEQUENCE_GEOMETRY: Record<string, SequenceGeometry> = {
  moki_walk: {
    layer: { x: 0.056, y: 0.450, width: 0.630, height: 0.350, end_x: 0.320 },
    characters: {
      cat_moki_01: {
        x: 0.415, y: 0.482, scale: 1, anchor_x: 0.5, anchor_y: 1,
        width: 0.440, height: 0.298,
        head_anchor: { x: 0.635, y: 0.535 },
        body_anchor: { x: 0.635, y: 0.670 },
      },
    },
  },
  luma_wait_wave: {
    layer: { x: 0.185, y: 0.450, width: 0.630, height: 0.350 },
    characters: {
      fox_luma_01: {
        x: 0.279, y: 0.482, scale: 1, anchor_x: 0.5, anchor_y: 1,
        width: 0.440, height: 0.298,
        head_anchor: { x: 0.499, y: 0.535 },
        body_anchor: { x: 0.499, y: 0.670 },
      },
    },
  },
  couple_hug: {
    layer: { x: 0.083, y: 0.427, width: 0.833, height: 0.469 },
    characters: {
      cat_moki_01: {
        x: 0.190, y: 0.455, scale: 1, anchor_x: 0.5, anchor_y: 1,
        width: 0.310, height: 0.390,
        head_anchor: { x: 0.345, y: 0.535 },
        body_anchor: { x: 0.345, y: 0.710 },
      },
      fox_luma_01: {
        x: 0.490, y: 0.455, scale: 1, anchor_x: 0.5, anchor_y: 1,
        width: 0.310, height: 0.390,
        head_anchor: { x: 0.645, y: 0.535 },
        body_anchor: { x: 0.645, y: 0.710 },
      },
    },
  },
};

const ANCHORS: Record<string, { x: number; y: number; width: number }> = {
  upper_left: { x: 64, y: 140, width: 430 },
  upper_center: { x: 180, y: 130, width: 720 },
  upper_right: { x: 466, y: 140, width: 430 },
  middle_left: { x: 64, y: 350, width: 430 },
  middle_right: { x: 586, y: 350, width: 430 },
};

const ACCENT_COLORS: Record<string, string> = {
  cat_moki_01: "#4C86C6",
  fox_luma_01: "#E982A1",
};

const ALTERNATE_IMAGE_MOTIONS = new Set([
  "two_frame_reaction",
  "simple_blush_change",
  "simple_eye_close_change",
]);

const SUPPORTED_MOTIONS = new Set([
  "static_hold",
  "slow_zoom",
  "slow_pan",
  "slight_shake",
  ...ALTERNATE_IMAGE_MOTIONS,
  "minimal_environmental_overlay",
]);

const MUSIC_MODES = new Set([
  "ORIGINAL_SAFE",
  "TREND_STYLE_SAFE",
]);

// v1 and the later local review-v2 were oscillator/noise synthesis. They are
// intentionally not addressable from the render contract. A new effect only
// becomes usable after a human has reviewed an actual Foley/generated-Foley
// asset and supplied it explicitly for the render request.
export const SOUND_LIBRARY_VERSION = "moki_luma_sfx_v4_real_foley_review";
export const LEGACY_SOUND_LIBRARY_STATUS = "quarantined";

const SOUND_VARIANT_EVENT = {
  kiss_single_soft: "kiss",
  kiss_double_soft: "kiss",
  kiss_triple_playful: "kiss",
  kiss_flurry_four: "kiss",
  kiss_flurry_five: "kiss",
  kiss_long_romantic: "kiss",
  hug_fabric_soft: "hug",
  paw_steps_two_soft: "walking",
  paw_steps_four_soft: "walking",
  stomp_pair_soft: "stomp",
  door_open_soft: "door",
  door_close_soft: "door",
  phone_message_soft: "message",
  surprise_breath_soft: "surprise",
  pout_hmph_soft: "pout",
  waiting_foot_tap_soft: "waiting",
  hoodie_fabric_shift_soft: "fabric",
  binocular_adjust_soft: "binoculars",
  boop_touch_soft: "boop",
} as const;
type SoundVariant = keyof typeof SOUND_VARIANT_EVENT;
const SOUND_VARIANT_SET = new Set<string>(Object.keys(SOUND_VARIANT_EVENT));
const SOUND_SOURCE_TYPES = new Set(["recorded_foley", "generated_foley"]);

const RELEASED_SOUND_ASSETS = new Set<string>([
  // Intentionally empty until the candidate package passes the human
  // listening-and-sync gate. Add only immutable, reviewed asset IDs here.
]);

const MOTION_ACTIONS = new Set([
  "idle_breath",
  "blink",
  "eye_roll",
  "head_turn",
  "walk_cycle",
  "foot_tap",
  "stomp",
  "kiss_contact",
  "hug_squeeze",
  "door_open",
  "door_close",
  "binocular_scan",
  "boop_touch",
  "phone_reaction",
]);

const SILENT_MOTION_ACTIONS = new Set([
  "idle_breath",
  "blink",
  "eye_roll",
  "head_turn",
  "binocular_scan",
]);

const SOUND_EVENT_FOR_MOTION: Record<string, string> = {
  walk_cycle: "walking",
  foot_tap: "waiting",
  stomp: "stomp",
  kiss_contact: "kiss",
  hug_squeeze: "hug",
  door_open: "door",
  door_close: "door",
  boop_touch: "boop",
  phone_reaction: "message",
};

export type JsonObject = Record<string, unknown>;

export class RenderContractError extends Error {
  readonly code: string;

  constructor(code: string) {
    super(code);
    this.name = "RenderContractError";
    this.code = code;
  }
}

function requireContract(condition: unknown, code: string): asserts condition {
  if (!condition) throw new RenderContractError(code);
}

function finiteUnit(value: number): boolean {
  return Number.isFinite(value) && value >= 0 && value <= 1;
}

function validateNormalizedPoint(point: NormalizedPoint, code: string): void {
  requireContract(finiteUnit(point.x) && finiteUnit(point.y), code);
}

function validateCharacterGeometry(characterId: string, geometry: CharacterGeometry): void {
  requireContract(
    finiteUnit(geometry.x) && finiteUnit(geometry.y) && geometry.width > 0 && geometry.height > 0,
    `${characterId}: CHARACTER_GEOMETRY_INVALID`,
  );
  requireContract(geometry.scale === 1, `${characterId}: UNEXPECTED_SCALE_CHANGE`);
  requireContract(finiteUnit(geometry.anchor_x) && finiteUnit(geometry.anchor_y), `${characterId}: INVALID_ANCHOR`);
  requireContract(
    geometry.x >= CHARACTER_SAFE_FRAME.left &&
      geometry.y >= CHARACTER_SAFE_FRAME.top &&
      geometry.x + geometry.width <= CHARACTER_SAFE_FRAME.right &&
      geometry.y + geometry.height <= CHARACTER_SAFE_FRAME.bottom,
    `${characterId}: CHARACTER_OUT_OF_SAFE_FRAME`,
  );
  validateNormalizedPoint(geometry.head_anchor, `${characterId}: HEAD_ANCHOR_INVALID`);
  validateNormalizedPoint(geometry.body_anchor, `${characterId}: BODY_ANCHOR_INVALID`);
  requireContract(
    geometry.head_anchor.x >= geometry.x && geometry.head_anchor.x <= geometry.x + geometry.width &&
      geometry.head_anchor.y >= geometry.y && geometry.head_anchor.y <= geometry.y + geometry.height,
    `${characterId}: HEAD_ANCHOR_OUTSIDE_CHARACTER`,
  );
  requireContract(
    geometry.body_anchor.x >= geometry.x && geometry.body_anchor.x <= geometry.x + geometry.width &&
      geometry.body_anchor.y >= geometry.y && geometry.body_anchor.y <= geometry.y + geometry.height,
    `${characterId}: BODY_ANCHOR_OUTSIDE_CHARACTER`,
  );
}

export function validateSequenceGeometry(sequence: string): SequenceGeometry {
  const profile = SEQUENCE_GEOMETRY[sequence];
  requireContract(profile !== undefined, `${sequence}: CHARACTER_GEOMETRY_MISSING`);
  const steps = [profile.layer.x, profile.layer.end_x ?? profile.layer.x];
  for (const x of steps) {
    requireContract(
      x >= CHARACTER_SAFE_FRAME.left &&
        profile.layer.y >= CHARACTER_SAFE_FRAME.top &&
        x + profile.layer.width <= CHARACTER_SAFE_FRAME.right &&
        profile.layer.y + profile.layer.height <= CHARACTER_SAFE_FRAME.bottom,
      `${sequence}: MOTION_LAYER_OUT_OF_SAFE_FRAME`,
    );
  }
  for (const [characterId, geometry] of Object.entries(profile.characters)) {
    validateCharacterGeometry(characterId, geometry);
  }
  return profile;
}

function pixelBox(box: { x: number; y: number; width: number; height: number }): { x: number; y: number; width: number; height: number } {
  return {
    x: Math.round(box.x * CANVAS_WIDTH),
    y: Math.round(box.y * CANVAS_HEIGHT),
    width: Math.round(box.width * CANVAS_WIDTH),
    height: Math.round(box.height * CANVAS_HEIGHT),
  };
}

function speakerHeadAnchor(sequence: string, speakerId: string): { x: number; y: number } {
  const profile = validateSequenceGeometry(sequence);
  const character = profile.characters[speakerId];
  requireContract(character !== undefined, `${speakerId}: BUBBLE_SPEAKER_NOT_IN_MOTION_LAYER`);
  return {
    x: Math.round(character.head_anchor.x * CANVAS_WIDTH),
    y: Math.round(character.head_anchor.y * CANVAS_HEIGHT),
  };
}

function objectValue(value: unknown, code: string): JsonObject {
  requireContract(value !== null && typeof value === "object" && !Array.isArray(value), code);
  return value as JsonObject;
}

function arrayValue(value: unknown, code: string): unknown[] {
  requireContract(Array.isArray(value), code);
  return value;
}

function stringValue(value: unknown, code: string): string {
  requireContract(typeof value === "string" && value.length > 0, code);
  return value;
}

function numberValue(value: unknown, code: string): number {
  requireContract(typeof value === "number" && Number.isFinite(value), code);
  return value;
}

function arraysEqual(left: unknown, right: unknown[]): boolean {
  return Array.isArray(left) && left.length === right.length && left.every((value, index) => value === right[index]);
}

function isHttpsUrl(value: unknown): value is string {
  if (typeof value !== "string" || !value.startsWith("https://")) return false;
  try {
    return Boolean(new URL(value).hostname);
  } catch {
    return false;
  }
}

function cacheBustedAssetUrl(value: unknown): string {
  const source = stringValue(value, "ASSET_URL_MISSING");
  requireContract(isHttpsUrl(source), "ASSET_URL_INVALID");
  const url = new URL(source);
  url.searchParams.set("v", TEMPLATE_VERSION);
  return url.toString();
}

function wordCount(value: string): number {
  return value.trim().split(/\s+/u).filter(Boolean).length;
}

function round3(value: number): number {
  return Math.round((value + Number.EPSILON) * 1000) / 1000;
}

function escapeHtml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#x27;");
}

function validateStory(story: JsonObject): void {
  requireContract(story.schema_version === "1.0", "STORY_SCHEMA_VERSION_INVALID");
  requireContract(story.status === "generated", "STORY_PAYLOAD_STATUS_INVALID");
  requireContract(story.language === "en", "STORY_LANGUAGE_INVALID");
  requireContract(story.positive_ending === true, "POSITIVE_ENDING_MISSING");
  requireContract([3, 4, 5, 6].includes(story.scene_count as number), "SCENE_COUNT_INVALID");
  requireContract(typeof story.duration_seconds === "number" && story.duration_seconds >= 5 && story.duration_seconds <= 20, "STORY_DURATION_INVALID");

  const canonical = objectValue(story.canonical_system, "CANONICAL_SYSTEM_MISSING");
  requireContract(canonical.style_id === "plain_chubby_comic_v2", "STYLE_ID_INVALID");
  requireContract(arraysEqual(canonical.character_ids, CHARACTER_IDS), "CHARACTER_IDS_INVALID");
  requireContract(arraysEqual(canonical.reference_ids, CANONICAL_REFERENCE_IDS), "CANONICAL_REFERENCE_ORDER_INVALID");
  requireContract(canonical.character_freeze === "active", "CHARACTER_FREEZE_INACTIVE");

  const production = objectValue(story.production_constraints, "PRODUCTION_CONSTRAINTS_MISSING");
  requireContract(production.width_px === CANVAS_WIDTH, "STORY_WIDTH_INVALID");
  requireContract(production.height_px === CANVAS_HEIGHT, "STORY_HEIGHT_INVALID");
  requireContract(production.aspect_ratio === "9:16", "STORY_ASPECT_RATIO_INVALID");
  requireContract(production.embedded_text_forbidden === true, "EMBEDDED_TEXT_GUARD_MISSING");

  const scenes = arrayValue(story.scenes, "SCENES_ARRAY_MISSING").map((value) => objectValue(value, "SCENE_OBJECT_INVALID"));
  requireContract(scenes.length === story.scene_count, "SCENE_COUNT_MISMATCH");
  requireContract(scenes.every((scene, index) => scene.scene_id === `scene_${index + 1}`), "SCENE_SEQUENCE_INVALID");
  requireContract(scenes.every((scene, index) => scene.scene_number === index + 1), "SCENE_NUMBER_SEQUENCE_INVALID");
  requireContract(scenes.at(-1)?.function === "resolution", "RESOLUTION_SCENE_MISSING");
  const durationTotal = scenes.reduce((sum, scene) => sum + numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID"), 0);
  requireContract(durationTotal === story.duration_seconds, "DURATION_TOTAL_MISMATCH");

  for (const scene of scenes) {
    const sceneId = String(scene.scene_id ?? "scene_unknown");
    requireContract(arraysEqual(scene.canonical_reference_ids, CANONICAL_REFERENCE_IDS), `${sceneId}: CANONICAL_REFERENCE_ORDER_INVALID`);
    const motion = objectValue(scene.motion, `${sceneId}: MOTION_MISSING`);
    requireContract(SUPPORTED_MOTIONS.has(String(motion.type)), `${sceneId}: UNSUPPORTED_MOTION`);
    validateMotionBeats(scene, sceneId);
    const dialogue = arrayValue(scene.dialogue ?? [], "DIALOGUE_COUNT_INVALID").map((value) => objectValue(value, "DIALOGUE_OBJECT_INVALID"));
    requireContract(dialogue.length <= 2, "DIALOGUE_COUNT_INVALID");
    requireContract(dialogue.every((bubble, index) => bubble.bubble_order === index + 1), `${sceneId}: DIALOGUE_ORDER_INVALID`);
    // Free-text sound events used by older stories are unsafe: the renderer
    // cannot know whether "kisses" means one kiss or a timed sequence. Audio
    // is now accepted only as explicit reviewed sound_cues on the render
    // request, never inferred from prose.
    requireContract(scene.sound_events === undefined, `${sceneId}: LEGACY_SOUND_EVENTS_QUARANTINED`);
    const presentCharacters = new Set(
      arrayValue(scene.characters ?? [], "CHARACTERS_ARRAY_MISSING")
        .map((value) => objectValue(value, "CHARACTER_OBJECT_INVALID"))
        .filter((character) => character.visual_presence === "on_screen")
        .map((character) => String(character.character_id)),
    );
    for (const bubble of dialogue) {
      const text = stringValue(bubble.text, "DIALOGUE_TEXT_MISSING").trim();
      requireContract(wordCount(text) <= 12, "DIALOGUE_WORD_LIMIT_EXCEEDED");
      const explicitMode = bubble.mode ?? bubble.dialogue_mode ?? bubble.bubble_type;
      requireContract(explicitMode === undefined || explicitMode === "speech" || explicitMode === "thought", "DIALOGUE_MODE_INVALID");
      requireContract(typeof bubble.bubble_anchor === "string" && bubble.bubble_anchor in ANCHORS, "DIALOGUE_ANCHOR_INVALID");
      requireContract(presentCharacters.has(String(bubble.speaker_character_id)), "DIALOGUE_SPEAKER_NOT_ON_SCREEN");
    }
  }
}

function validateMotionBeats(scene: JsonObject, sceneId: string): void {
  const sceneDuration = numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID");
  const beats = arrayValue(scene.motion_beats, `${sceneId}: MOTION_BEATS_MISSING`)
    .map((entry) => objectValue(entry, `${sceneId}: MOTION_BEAT_INVALID`))
    .sort((left, right) => Number(left.start_seconds) - Number(right.start_seconds));
  requireContract(beats.length >= 1 && beats.length <= 8, `${sceneId}: MOTION_BEAT_COUNT_INVALID`);

  const ids = new Set<string>();
  const ranges: Array<[number, number]> = [];
  for (const beat of beats) {
    const beatId = stringValue(beat.motion_beat_id, `${sceneId}: MOTION_BEAT_ID_MISSING`);
    requireContract(!ids.has(beatId), `${sceneId}: DUPLICATE_MOTION_BEAT_ID`);
    ids.add(beatId);
    const action = stringValue(beat.action, `${beatId}: MOTION_ACTION_MISSING`);
    requireContract(MOTION_ACTIONS.has(action), `${beatId}: MOTION_ACTION_INVALID`);
    const start = numberValue(beat.start_seconds, `${beatId}: MOTION_START_INVALID`);
    const duration = numberValue(beat.duration_seconds, `${beatId}: MOTION_DURATION_INVALID`);
    const repeatCount = beat.repeat_count === undefined ? 1 : numberValue(beat.repeat_count, `${beatId}: MOTION_REPEAT_COUNT_INVALID`);
    requireContract(Number.isInteger(repeatCount) && repeatCount >= 1 && repeatCount <= 8, `${beatId}: MOTION_REPEAT_COUNT_INVALID`);
    requireContract(beat.continuous === true, `${beatId}: MOTION_MUST_BE_CONTINUOUS`);
    requireContract(start >= 0 && duration >= 0.12 && start + duration <= sceneDuration + 0.001, `${beatId}: MOTION_OUTSIDE_SCENE`);
    ranges.push([start, Math.min(sceneDuration, start + duration)]);
  }

  let covered = 0;
  let cursor = 0;
  for (const [start, end] of ranges) {
    if (end <= cursor) continue;
    covered += end - Math.max(start, cursor);
    cursor = Math.max(cursor, end);
  }
  requireContract(covered / sceneDuration >= 0.7, `${sceneId}: CONTINUOUS_MOTION_COVERAGE_TOO_LOW`);
}

function normalizeSceneAssetRows(rows: unknown): JsonObject[] {
  return arrayValue(rows, "SCENE_ASSET_ROWS_MISSING").map((value) => {
    const row = objectValue(value, "SCENE_ASSET_ROW_INVALID");
    if (typeof row.scene_id === "string") return row;
    const scene = objectValue(row.scenes, "SCENE_ASSET_SCENE_RELATION_MISSING");
    const asset = objectValue(row.assets, "SCENE_ASSET_ASSET_RELATION_MISSING");
    const metadata = asset.metadata === null || asset.metadata === undefined
      ? {}
      : objectValue(asset.metadata, "SCENE_ASSET_METADATA_INVALID");
    requireContract(row.role === "primary_scene_image", "SCENE_ASSET_ROLE_INVALID");
    requireContract(row.validation_status === "passed", "SCENE_ASSET_VALIDATION_NOT_PASSED");
    requireContract(row.is_selected === true, "SCENE_ASSET_NOT_SELECTED");
    return {
      scene_id: scene.scene_id,
      asset_id: row.asset_id ?? asset.asset_id,
      asset_status: asset.status,
      storage_bucket: asset.storage_bucket,
      primary_image_url: asset.public_url,
      alternate_image_url: asset.alternate_image_url ?? metadata.alternate_image_url ?? null,
      environment_overlay_url: asset.environment_overlay_url ?? metadata.environment_overlay_url ?? null,
    };
  });
}

function validateSceneAssets(story: JsonObject, assets: JsonObject[]): Map<string, JsonObject> {
  requireContract(assets.length === story.scene_count, "SCENE_ASSET_COUNT_MISMATCH");
  const indexed = new Map<string, JsonObject>();
  for (const asset of assets) {
    const sceneId = stringValue(asset.scene_id, "SCENE_ASSET_SCENE_ID_MISSING");
    requireContract(!indexed.has(sceneId), "DUPLICATE_SCENE_ASSET_MAPPING");
    requireContract(asset.asset_status === "approved", `${sceneId}: ASSET_NOT_APPROVED`);
    requireContract(asset.storage_bucket === "assets-public", `${sceneId}: ASSET_BUCKET_INVALID`);
    requireContract(isHttpsUrl(asset.primary_image_url), `${sceneId}: PRIMARY_IMAGE_URL_INVALID`);
    for (const key of ["alternate_image_url", "environment_overlay_url"] as const) {
      const optionalUrl = asset[key];
      requireContract(optionalUrl === null || optionalUrl === undefined || isHttpsUrl(optionalUrl), `${sceneId}: ${key.toUpperCase()}_INVALID`);
    }
    indexed.set(sceneId, asset);
  }
  const expected = new Set(arrayValue(story.scenes, "SCENES_ARRAY_MISSING").map((value) => String(objectValue(value, "SCENE_OBJECT_INVALID").scene_id)));
  requireContract(indexed.size === expected.size && [...expected].every((sceneId) => indexed.has(sceneId)), "SCENE_ASSET_MAPPING_INCOMPLETE");
  return indexed;
}

function validateRenderInput(renderInput: JsonObject): Map<string, JsonObject> {
  requireContract(renderInput.schema_version === "1.0", "RENDER_INPUT_SCHEMA_VERSION_INVALID");
  requireContract(renderInput.template_version === TEMPLATE_VERSION, "TEMPLATE_VERSION_INVALID");
  stringValue(renderInput.render_job_id, "RENDER_JOB_ID_MISSING");
  stringValue(renderInput.render_idempotency_key, "RENDER_IDEMPOTENCY_KEY_MISSING");
  requireContract(typeof renderInput.render_revision === "number" && renderInput.render_revision >= 1, "RENDER_REVISION_INVALID");
  requireContract(["persisted", "asset_resolution_pending", "assets_ready", "render_pending"].includes(String(renderInput.story_record_status)), "STORY_RECORD_STATUS_INVALID");
  const story = objectValue(renderInput.story, "STORY_OBJECT_MISSING");
  validateStory(story);
  const options = objectValue(renderInput.render_options, "RENDER_OPTIONS_MISSING");
  requireContract(options.quality === "high", "RENDER_QUALITY_INVALID");
  requireContract(typeof options.cache === "boolean", "RENDER_CACHE_FLAG_INVALID");
  requireContract(options.dialogue_mode === "speech_bubbles_only", "DIALOGUE_MODE_INVALID");
  const audio = objectValue(renderInput.background_audio, "BACKGROUND_AUDIO_MISSING");
  requireContract(audio.enabled === true, "BACKGROUND_AUDIO_REQUIRED");
  const musicMode = String(audio.music_mode ?? "ORIGINAL_SAFE");
  requireContract(MUSIC_MODES.has(musicMode), "BACKGROUND_AUDIO_MODE_INVALID");
  if (audio.enabled) {
    requireContract(musicMode !== "PLATFORM_TREND", "PLATFORM_TREND_AUDIO_MUST_BE_ADDED_IN_APP");
    requireContract(audio.asset_status === "approved", "BACKGROUND_AUDIO_NOT_APPROVED");
    requireContract(audio.storage_bucket === "audio-private", "BACKGROUND_AUDIO_BUCKET_INVALID");
    requireContract(typeof audio.storage_path === "string" && audio.storage_path.startsWith("music/v5/"), "BACKGROUND_AUDIO_PATH_INVALID");
    requireContract(typeof audio.volume === "number" && audio.volume >= 0 && audio.volume <= 0.25, "BACKGROUND_AUDIO_VOLUME_INVALID");
    requireContract(audio.rights_confirmed === true, "BACKGROUND_AUDIO_RIGHTS_UNCONFIRMED");
  }
  validateSoundCues(renderInput.sound_cues ?? [], story);
  const spriteMotion = objectValue(renderInput.sprite_motion ?? { enabled: false }, "SPRITE_MOTION_INVALID");
  requireContract(spriteMotion.enabled === true, "PLANAR_CHARACTER_MOTION_REQUIRED");
  let spriteAssetIndex: Map<string, JsonObject> | null = null;
  if (spriteMotion.enabled) {
    requireContract(spriteMotion.mode === "planar_layered_v4", "SPRITE_MOTION_MODE_INVALID");
    requireContract(spriteMotion.background_mode === "scene_plate_v2", "SPRITE_BACKGROUND_MODE_INVALID");
    const sequenceByScene = objectValue(spriteMotion.sequence_by_scene, "SPRITE_SEQUENCE_MAP_MISSING");
    const backgroundByScene = objectValue(spriteMotion.background_by_scene, "SPRITE_BACKGROUND_MAP_MISSING");
    spriteAssetIndex = new Map<string, JsonObject>();
    for (const sceneValue of arrayValue(story.scenes, "SCENES_ARRAY_MISSING")) {
      const scene = objectValue(sceneValue, "SCENE_OBJECT_INVALID");
      const sceneId = stringValue(scene.scene_id, "SCENE_ID_MISSING");
      const sequence = String(sequenceByScene[sceneId]);
      requireContract(SPRITE_SEQUENCES.has(sequence), `${sceneId}: SPRITE_SEQUENCE_INVALID`);
      requireContract(RELEASED_SEQUENCE_BY_SCENE[sceneId] === sequence, `${sceneId}: MOTION_ACTION_MISMATCH`);
      const geometry = validateSequenceGeometry(sequence);
      const visibleCharacters = arrayValue(scene.characters ?? [], "CHARACTERS_ARRAY_MISSING")
        .map((value) => objectValue(value, "CHARACTER_OBJECT_INVALID"))
        .filter((character) => character.visual_presence === "on_screen")
        .map((character) => String(character.character_id));
      requireContract(
        visibleCharacters.every((characterId) => geometry.characters[characterId] !== undefined),
        `${sceneId}: CHARACTER_MOTION_BINDING_INVALID`,
      );
      const background = String(backgroundByScene[sceneId]);
      requireContract(BACKGROUND_PLATES.has(background), `${sceneId}: SPRITE_BACKGROUND_INVALID`);
      spriteAssetIndex.set(sceneId, {
        scene_id: sceneId,
        asset_id: `background_plate:${background}`,
        asset_status: "approved",
        storage_bucket: "assets-public",
        primary_image_url: `${BACKGROUND_ASSET_ROOT}/${background}.png?v=${TEMPLATE_VERSION}`,
      });
    }
  }
  const webhook = objectValue(renderInput.webhook, "WEBHOOK_MISSING");
  requireContract(["none", "connection_id"].includes(String(webhook.strategy)), "WEBHOOK_STRATEGY_INVALID");
  if (webhook.strategy === "connection_id") stringValue(webhook.connection_id, "WEBHOOK_CONNECTION_ID_MISSING");
  if (spriteAssetIndex) return spriteAssetIndex;
  const assets = normalizeSceneAssetRows(renderInput.scene_assets);
  return validateSceneAssets(story, assets);
}

function validateSoundCues(value: unknown, story: JsonObject): void {
  const cues = arrayValue(value, "SOUND_CUES_INVALID").map((entry) => objectValue(entry, "SOUND_CUE_INVALID"));
  requireContract(cues.length <= 12, "TOO_MANY_SOUND_CUES");
  const scenes = new Map(
    arrayValue(story.scenes, "SCENES_ARRAY_MISSING")
      .map((entry) => objectValue(entry, "SCENE_OBJECT_INVALID"))
      .map((scene) => [String(scene.scene_id), scene]),
  );
  const cueIds = new Set<string>();
  for (const cue of cues) {
    const cueId = stringValue(cue.cue_id, "SOUND_CUE_ID_MISSING");
    requireContract(!cueIds.has(cueId), "DUPLICATE_SOUND_CUE_ID");
    cueIds.add(cueId);
    const sceneId = stringValue(cue.scene_id, `${cueId}: SOUND_CUE_SCENE_ID_MISSING`);
    const scene = scenes.get(sceneId);
    requireContract(scene !== undefined, `${cueId}: SOUND_CUE_SCENE_NOT_FOUND`);
    const motionBeatId = stringValue(cue.motion_beat_id, `${cueId}: MOTION_BEAT_REFERENCE_MISSING`);
    const motionBeat = arrayValue(scene.motion_beats, `${sceneId}: MOTION_BEATS_MISSING`)
      .map((entry) => objectValue(entry, `${sceneId}: MOTION_BEAT_INVALID`))
      .find((beat) => beat.motion_beat_id === motionBeatId);
    requireContract(motionBeat !== undefined, `${cueId}: MOTION_BEAT_REFERENCE_INVALID`);
    const variant = stringValue(cue.variant, `${cueId}: SOUND_VARIANT_MISSING`);
    requireContract(SOUND_VARIANT_SET.has(variant), `${cueId}: SOUND_VARIANT_NOT_ALLOWED`);
    const motionAction = stringValue(motionBeat.action, `${motionBeatId}: MOTION_ACTION_MISSING`);
    requireContract(!SILENT_MOTION_ACTIONS.has(motionAction), `${cueId}: SILENT_MOTION_MUST_NOT_HAVE_SFX`);
    requireContract(SOUND_EVENT_FOR_MOTION[motionAction] === SOUND_VARIANT_EVENT[variant as SoundVariant], `${cueId}: SOUND_DOES_NOT_MATCH_VISIBLE_ACTION`);
    requireContract(cue.review_status === "approved", `${cueId}: SOUND_ASSET_NOT_APPROVED`);
    requireContract(SOUND_SOURCE_TYPES.has(String(cue.source_type)), `${cueId}: SYNTHETIC_SOUND_SOURCE_FORBIDDEN`);
    requireContract(cue.rights_confirmed === true, `${cueId}: SOUND_RIGHTS_UNCONFIRMED`);
    requireContract(isHttpsUrl(cue.url), `${cueId}: SOUND_URL_INVALID`);
    requireContract(typeof cue.asset_id === "string" && cue.asset_id.length > 0, `${cueId}: SOUND_ASSET_ID_MISSING`);
    const start = numberValue(cue.start_seconds, `${cueId}: SOUND_START_INVALID`);
    requireContract(start >= 0 && start <= numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID") - 0.05, `${cueId}: SOUND_START_OUTSIDE_SCENE`);
    requireContract(Math.abs(start - numberValue(motionBeat.start_seconds, `${motionBeatId}: MOTION_START_INVALID`)) <= 0.15, `${cueId}: SOUND_NOT_SYNCHRONIZED_TO_MOTION`);
    requireContract(typeof cue.volume === "number" && cue.volume >= 0.05 && cue.volume <= 0.6, `${cueId}: SOUND_VOLUME_INVALID`);
    const declaredCount = cue.action_count;
    const expectedCount = variant === "kiss_single_soft" || variant === "kiss_long_romantic"
      ? 1
      : variant === "kiss_double_soft" || variant === "paw_steps_two_soft" || variant === "stomp_pair_soft"
      ? 2
      : variant === "kiss_triple_playful"
      ? 3
      : variant === "kiss_flurry_four" || variant === "paw_steps_four_soft"
      ? 4
      : variant === "kiss_flurry_five"
      ? 5
      : null;
    requireContract(expectedCount === null || declaredCount === expectedCount, `${cueId}: SOUND_ACTION_COUNT_MISMATCH`);
    const motionCount = motionBeat.repeat_count === undefined ? 1 : numberValue(motionBeat.repeat_count, `${motionBeatId}: MOTION_REPEAT_COUNT_INVALID`);
    requireContract(declaredCount === undefined || declaredCount === motionCount, `${cueId}: SOUND_MOTION_REPEAT_COUNT_MISMATCH`);
    requireContract(RELEASED_SOUND_ASSETS.has(String(cue.asset_id)), `${cueId}: SOUND_ASSET_NOT_IN_RELEASE_CATALOG`);
  }
}

function sequenceForScene(scene: JsonObject): string {
  const sceneId = stringValue(scene.scene_id, "SCENE_ID_MISSING");
  const sequence = RELEASED_SEQUENCE_BY_SCENE[sceneId];
  requireContract(typeof sequence === "string", `${sceneId}: SPRITE_SEQUENCE_INVALID`);
  return sequence;
}

function tailSideForTarget(targetX: number): string {
  if (targetX < CANVAS_WIDTH * 0.45) return "left";
  if (targetX > CANVAS_WIDTH * 0.55) return "right";
  return "center";
}

function bubbleHeight(text: string, width: number): number {
  const count = text.trim().length;
  if (width >= 700) return count <= 42 ? 170 : 210;
  if (count <= 22) return 170;
  if (count <= 45) return 210;
  return 245;
}

function bubbleFontSize(text: string, width: number): number {
  const count = text.trim().length;
  if (width >= 700) return count <= 58 ? 50 : 46;
  if (count <= 34) return 50;
  if (count <= 56) return 46;
  return 42;
}

function bubbleHtml(
  text: string,
  elementWidth: number,
  elementHeight: number,
  bodyX: number,
  bodyWidth: number,
  bodyHeight: number,
  tailX: number,
  tailY: number,
  fontSize: number,
  speakerId: string,
): string {
  const radius = 34;
  const bottom = bodyHeight - 8;
  const leftJoin = Math.max(bodyX + radius + 12, Math.min(bodyX + bodyWidth - radius - 44, tailX - 16));
  const rightJoin = Math.max(bodyX + radius + 44, Math.min(bodyX + bodyWidth - radius - 12, tailX + 16));
  const path = `M${bodyX + radius} 8H${bodyX + bodyWidth - radius}Q${bodyX + bodyWidth - 8} 8 ${bodyX + bodyWidth - 8} ${radius}` +
    `V${bottom - radius}Q${bodyX + bodyWidth - 8} ${bottom} ${bodyX + bodyWidth - radius} ${bottom}` +
    `H${rightJoin}L${tailX} ${tailY}L${leftJoin} ${bottom}H${bodyX + radius}` +
    `Q${bodyX + 8} ${bottom} ${bodyX + 8} ${bottom - radius}V${radius}Q${bodyX + 8} 8 ${bodyX + radius} 8Z`;
  const textInset = 34;
  return `<div data-moki-luma-bubble='speech-v4' data-speaker-id='${speakerId}' data-tail-target-x='${Math.round(tailX)}' data-tail-target-y='${Math.round(tailY)}' style='width:100%;height:100%;overflow:hidden'>` +
    `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 ${elementWidth} ${elementHeight}' width='100%' height='100%'>` +
    `<path d='${path}' fill='#FFFFFF' stroke='#111111' stroke-width='10' stroke-linejoin='round'/>` +
    `<foreignObject x='${bodyX + textInset}' y='22' width='${bodyWidth - textInset * 2}' height='${bodyHeight - 52}'>` +
    `<div xmlns='http://www.w3.org/1999/xhtml' style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;text-align:center;font-family:Nunito,Arial,sans-serif;font-size:${fontSize}px;font-weight:800;line-height:1.12;color:#111111;overflow-wrap:anywhere;">${escapeHtml(text)}</div>` +
    "</foreignObject></svg></div>";
}

function dialogueTiming(count: number, sceneDuration: number): Array<[number, number]> {
  if (count === 0) return [];
  if (count === 1) return [[0.4, round3(Math.max(1.2, sceneDuration - 0.4 - 0.35))]];
  const secondStart = Math.max(1.6, round3(sceneDuration * 0.5));
  const firstStart = 0.35;
  return [
    [firstStart, round3(Math.max(1.2, secondStart - firstStart - 0.15))],
    [secondStart, round3(Math.max(1.2, sceneDuration - secondStart - 0.35))],
  ];
}

type BubbleMode = "speech" | "thought";

function resolveBubbleMode(bubble: JsonObject): BubbleMode {
  const explicitMode = bubble.mode ?? bubble.dialogue_mode ?? bubble.bubble_type;
  if (explicitMode !== undefined) {
    requireContract(explicitMode === "speech" || explicitMode === "thought", "DIALOGUE_MODE_INVALID");
    return explicitMode;
  }
  // Compatibility for stories created before explicit bubble modes existed.
  return bubble.delivery === "quiet" ? "thought" : "speech";
}

function timedDecoration(
  id: string,
  text: string,
  x: number,
  y: number,
  width: number,
  height: number,
  start: number,
  duration: number,
  settings: JsonObject,
  zIndex: number,
): JsonObject {
  return {
    id,
    type: "text",
    style: "001",
    text,
    settings,
    position: "custom",
    x: Math.round(x),
    y: Math.round(y),
    width: Math.round(width),
    height: Math.round(height),
    start,
    duration,
    "fade-in": 0.15,
    "fade-out": 0.15,
    cache: true,
    "z-index": zIndex,
  };
}

function circleDecoration(
  id: string,
  x: number,
  y: number,
  size: number,
  fill: string,
  start: number,
  duration: number,
  zIndex: number,
): JsonObject {
  return timedDecoration(
    id,
    "•",
    x,
    y,
    size,
    size,
    start,
    duration,
    {
      "font-family": "Arial",
      "font-size": "1px",
      color: fill,
      "background-color": fill,
      "text-align": "center",
      "vertical-position": "center",
      "horizontal-position": "center",
      "line-height": "1",
      "border-radius": "50%",
    },
    zIndex,
  );
}

function ringDecorations(
  id: string,
  centerX: number,
  centerY: number,
  outerSize: number,
  accent: string,
  start: number,
  duration: number,
  zIndex: number,
): JsonObject[] {
  const innerSize = Math.max(8, outerSize - 10);
  return [
    circleDecoration(id + "_outline", centerX - outerSize / 2, centerY - outerSize / 2, outerSize, accent, start, duration, zIndex),
    circleDecoration(id + "_fill", centerX - innerSize / 2, centerY - innerSize / 2, innerSize, "#FFFDF9", start, duration, zIndex + 1),
  ];
}

function pointerCenterX(width: number, side: string): number {
  if (side === "left") return 78;
  if (side === "right") return width - 78;
  return width / 2;
}

function speechTailElements(
  id: string,
  anchor: { x: number; y: number; width: number },
  height: number,
  side: string,
  accent: string,
  start: number,
  duration: number,
): JsonObject[] {
  const centerX = anchor.x + pointerCenterX(anchor.width, side);
  return [
    timedDecoration(
      id + "_tail_outline",
      "▼",
      centerX - 38,
      anchor.y + height - 8,
      76,
      76,
      start,
      duration,
      {
        "font-family": "Arial",
        "font-size": "72px",
        "font-weight": "900",
        color: accent,
        "text-align": "center",
        "vertical-position": "center",
        "horizontal-position": "center",
        "line-height": "1",
      },
      20,
    ),
    timedDecoration(
      id + "_tail_fill",
      "▼",
      centerX - 29,
      anchor.y + height - 4,
      58,
      58,
      start,
      duration,
      {
        "font-family": "Arial",
        "font-size": "54px",
        "font-weight": "900",
        color: "#FFFDF9",
        "text-align": "center",
        "vertical-position": "center",
        "horizontal-position": "center",
        "line-height": "1",
      },
      21,
    ),
  ];
}

function thoughtCloudElements(
  id: string,
  anchor: { x: number; y: number; width: number },
  height: number,
  side: string,
  accent: string,
  start: number,
  duration: number,
): JsonObject[] {
  const elements: JsonObject[] = [];
  const lobes = [
    { x: 0.10, y: -0.03, size: 0.40 },
    { x: 0.29, y: -0.12, size: 0.52 },
    { x: 0.50, y: -0.16, size: 0.58 },
    { x: 0.71, y: -0.11, size: 0.50 },
    { x: 0.90, y: -0.02, size: 0.38 },
  ];
  for (const [index, lobe] of lobes.entries()) {
    const outerSize = Math.round(height * lobe.size);
    const centerX = anchor.x + anchor.width * lobe.x;
    const centerY = anchor.y + height * lobe.y + outerSize / 2;
    elements.push(...ringDecorations(id + "_cloud_" + index, centerX, centerY, outerSize, accent, start, duration, 20));
  }

  const originX = anchor.x + pointerCenterX(anchor.width, side);
  const direction = side === "left" ? -1 : side === "right" ? 1 : 0;
  const dots = [
    { dx: 0, dy: height + 18, size: 48 },
    { dx: direction * 24, dy: height + 64, size: 34 },
    { dx: direction * 40, dy: height + 102, size: 24 },
  ];
  for (const [index, dot] of dots.entries()) {
    elements.push(...ringDecorations(
      id + "_thought_dot_" + index,
      originX + dot.dx,
      anchor.y + dot.dy,
      dot.size,
      accent,
      start,
      duration,
      20,
    ));
  }
  return elements;
}

function buildDialogueElements(scene: JsonObject): JsonObject[] {
  const dialogue = arrayValue(scene.dialogue ?? [], "DIALOGUE_COUNT_INVALID")
    .map((value) => objectValue(value, "DIALOGUE_OBJECT_INVALID"))
    .sort((a, b) => Number(a.bubble_order) - Number(b.bubble_order));
  const timing = dialogueTiming(dialogue.length, numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID"));
  const elements: JsonObject[] = [];

  for (const [index, bubble] of dialogue.entries()) {
    const anchorName = stringValue(bubble.bubble_anchor, "DIALOGUE_ANCHOR_INVALID");
    const anchor = ANCHORS[anchorName];
    requireContract(anchor !== undefined, "DIALOGUE_ANCHOR_INVALID");
    const text = stringValue(bubble.text, "DIALOGUE_TEXT_MISSING").trim();
    const speakerId = stringValue(bubble.speaker_character_id, "DIALOGUE_SPEAKER_MISSING");
    requireContract(typeof ACCENT_COLORS[speakerId] === "string", "DIALOGUE_SPEAKER_INVALID");
    const sequence = sequenceForScene(scene);
    const target = speakerHeadAnchor(sequence, speakerId);
    const bubbleTiming = timing[index];
    requireContract(bubbleTiming !== undefined, "DIALOGUE_TIMING_INVALID");
    const [start, duration] = bubbleTiming;
    const side = tailSideForTarget(target.x);
    const mode = resolveBubbleMode(bubble);
    const id = String(scene.scene_id) + "_bubble_" + String(bubble.bubble_order);

    const renderedWidth = Math.min(anchor.width, 640);
    const renderedHeight = Math.round(renderedWidth * (mode === "thought" ? 720 / 900 : 520 / 900));
    const renderedX = Math.round(anchor.x + (anchor.width - renderedWidth) / 2);
    const renderedY = Math.round(anchor.y);
    const horizontalInset = Math.round(renderedWidth * (mode === "thought" ? 0.11 : 0.10));
    const textY = renderedY + Math.round(renderedHeight * (mode === "thought" ? 0.06 : 0.07));
    const textHeight = Math.round(renderedHeight * (mode === "thought" ? 0.62 : 0.66));

    if (mode === "speech") {
      const bodyHeight = bubbleHeight(text, renderedWidth);
      const speechY = Math.max(renderedY, Math.round(target.y - 560));
      const elementX = Math.min(renderedX, target.x - 24);
      const elementRight = Math.max(renderedX + renderedWidth, target.x + 24);
      const elementWidth = elementRight - elementX;
      const elementHeight = target.y - speechY + 12;
      const bodyX = renderedX - elementX;
      const tailX = target.x - elementX;
      const tailY = target.y - speechY;
      requireContract(
        elementX >= CHARACTER_SAFE_FRAME.left * CANVAS_WIDTH &&
          elementRight <= CHARACTER_SAFE_FRAME.right * CANVAS_WIDTH &&
          speechY >= CHARACTER_SAFE_FRAME.top * CANVAS_HEIGHT &&
          speechY + elementHeight <= CHARACTER_SAFE_FRAME.bottom * CANVAS_HEIGHT,
        `${scene.scene_id}: BUBBLE_OUT_OF_SAFE_FRAME`,
      );
      requireContract(Math.hypot(elementX + tailX - target.x, speechY + tailY - target.y) <= 1, `${scene.scene_id}: BUBBLE_TARGET_INVALID`);
      elements.push({
        id,
        type: "html",
        html: bubbleHtml(
          text,
          elementWidth,
          elementHeight,
          bodyX,
          renderedWidth,
          bodyHeight,
          tailX,
          tailY,
          bubbleFontSize(text, renderedWidth),
          speakerId,
        ),
        position: "custom",
        x: elementX,
        y: speechY,
        width: elementWidth,
        height: elementHeight,
        start,
        duration,
        "fade-in": 0.15,
        "fade-out": 0.15,
        cache: true,
        "z-index": 22,
        comment: `Approved speech-v4 bubble whose tail targets ${speakerId}.head_anchor at canvas (${target.x},${target.y}).`,
      });
      continue;
    }

    elements.push({
      id: id + "_shape",
      type: "image",
      src: bubbleAssetUrl(mode, side),
      position: "custom",
      x: renderedX,
      y: renderedY,
      width: Math.round(renderedWidth),
      height: renderedHeight,
      start,
      duration,
      "fade-in": 0.15,
      "fade-out": 0.15,
      cache: true,
      "z-index": 20,
      comment: "Approved comic_black_white_v1 " + mode + " bubble template.",
    });

    elements.push({
      id,
      type: "text",
      style: "001",
      text,
      settings: {
        "font-family": "Nunito",
        "font-size": String(bubbleFontSize(text, renderedWidth) - (mode === "thought" ? 2 : 0)) + "px",
        "font-weight": "800",
        color: "#111111",
        "background-color": "rgba(255,255,255,0)",
        "text-align": "center",
        "vertical-position": "center",
        "horizontal-position": "center",
        "line-height": "1.12",
        margin: "8px 12px",
        border: "0px solid transparent",
        "border-radius": "0px",
        "box-shadow": "none",
      },
      position: "custom",
      x: renderedX + horizontalInset,
      y: textY,
      width: Math.round(renderedWidth - horizontalInset * 2),
      height: textHeight,
      start,
      duration,
      "fade-in": 0.15,
      "fade-out": 0.15,
      cache: true,
      "z-index": 22,
      comment: mode + " bubble text for " + speakerId + "; shape is the approved black-and-white template.",
    });
  }

  return elements;
}

function primaryImageElement(scene: JsonObject, asset: JsonObject): JsonObject {
  const element: JsonObject = {
    id: `${scene.scene_id}_primary_image`,
    type: "image",
    src: cacheBustedAssetUrl(asset.primary_image_url),
    duration: -2,
    resize: "cover",
    cache: true,
    "z-index": 0,
    comment: `Approved scene image asset ${asset.asset_id}`,
  };
  const motion = objectValue(scene.motion, "MOTION_MISSING");
  const motionType = String(motion.type);
  const direction = String(motion.direction ?? "none");
  if (motionType === "slow_zoom") {
    element.zoom = direction === "out" ? -2 : 2;
    if (["left", "right"].includes(direction)) {
      element.pan = direction;
      element["pan-distance"] = 0.025;
      element["pan-crop"] = true;
    }
  } else if (motionType === "slow_pan") {
    element.pan = ["left", "right"].includes(direction) ? direction : "right";
    element["pan-distance"] = 0.035;
    element["pan-crop"] = true;
  } else if (motionType === "slight_shake") {
    delete element.resize;
    Object.assign(element, {
      position: "custom",
      x: -6,
      y: -6,
      width: 1092,
      height: 1932,
      keyframes: [
        { time: 0.0, x: -6, y: -6, easing: "linear" },
        { time: 0.14, x: -9, y: -5, easing: "ease-out-sine" },
        { time: 0.28, x: -3, y: -7, easing: "ease-in-out-sine" },
        { time: 0.42, x: -8, y: -6, easing: "ease-in-out-sine" },
        { time: 0.58, x: -6, y: -6, easing: "ease-out-sine" },
      ],
    });
  }
  return element;
}

function spriteBackgroundElement(renderInput: JsonObject, scene: JsonObject): JsonObject {
  const spriteMotion = objectValue(renderInput.sprite_motion, "SPRITE_MOTION_INVALID");
  const backgroundByScene = objectValue(spriteMotion.background_by_scene, "SPRITE_BACKGROUND_MAP_MISSING");
  const sceneId = stringValue(scene.scene_id, "SCENE_ID_MISSING");
  const background = String(backgroundByScene[sceneId]);
  requireContract(BACKGROUND_PLATES.has(background), `${sceneId}: SPRITE_BACKGROUND_INVALID`);
  return {
    id: `${sceneId}_background_plate`,
    type: "image",
    src: `${BACKGROUND_ASSET_ROOT}/${background}.png?v=${TEMPLATE_VERSION}`,
    duration: -2,
    resize: "cover",
    cache: true,
    "z-index": 0,
    comment: `Character-free motion/v2 background plate ${background}.`,
  };
}

function buildSpriteMotionElements(renderInput: JsonObject, scene: JsonObject): JsonObject[] {
  const spriteMotion = objectValue(renderInput.sprite_motion, "SPRITE_MOTION_INVALID");
  const sequenceByScene = objectValue(spriteMotion.sequence_by_scene, "SPRITE_SEQUENCE_MAP_MISSING");
  const sceneId = stringValue(scene.scene_id, "SCENE_ID_MISSING");
  const sequence = String(sequenceByScene[sceneId]);
  const spriteFile = SPRITE_FILES[sequence];
  requireContract(typeof spriteFile === "string", `${sceneId}: SPRITE_FILE_INVALID`);
  const sceneDuration = numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID");
  const geometry = validateSequenceGeometry(sequence);
  const layer = pixelBox(geometry.layer);
  const element: JsonObject = {
    id: `${sceneId}_${sequence}`,
    type: "video",
    src: `${ANIMATION_ASSET_ROOT}/${spriteFile}`,
    position: "custom",
    ...layer,
    duration: round3(sceneDuration),
    volume: 0,
    muted: true,
    "chroma-key": {
      color: "#00B140",
      similarity: 0.18,
      blend: 0.06,
    },
    cache: false,
    "z-index": 5,
    comment: `Approved 4-second, ${OUTPUT_FPS}-fps planar character-motion layer; normalized geometry; no intra-scene restart.`,
  };
  if (geometry.layer.end_x !== undefined) {
    const endX = Math.round(geometry.layer.end_x * CANVAS_WIDTH);
    element.keyframes = [
      { time: 0, x: layer.x, y: layer.y, easing: "ease-in-out-sine" },
      { time: round3(sceneDuration), x: endX, y: layer.y, easing: "ease-in-out-sine" },
    ];
  }
  return [element];
}

function buildVisualElements(scene: JsonObject, asset: JsonObject, isFinalScene: boolean): JsonObject[] {
  const motion = objectValue(scene.motion, "MOTION_MISSING");
  const motionType = String(motion.type);
  const sceneDuration = numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID");
  const elements: JsonObject[] = [];
  if (ALTERNATE_IMAGE_MOTIONS.has(motionType) && asset.alternate_image_url) {
    const switchTime = round3(sceneDuration * 0.52);
    const primary = primaryImageElement(scene, asset);
    primary.duration = round3(switchTime + 0.12);
    elements.push(primary);
    const alternate: JsonObject = {
      id: `${scene.scene_id}_alternate_image`,
      type: "image",
      src: cacheBustedAssetUrl(asset.alternate_image_url),
      start: switchTime,
      duration: round3(sceneDuration - switchTime),
      resize: "cover",
      "fade-in": 0.12,
      cache: true,
      "z-index": 1,
      comment: `Approved alternate state for ${motionType}`,
    };
    if (isFinalScene) alternate["fade-out"] = 0.45;
    elements.push(alternate);
  } else {
    const primary = primaryImageElement(scene, asset);
    if (ALTERNATE_IMAGE_MOTIONS.has(motionType)) primary.comment += `; ${motionType} fell back to static because no approved alternate image was supplied`;
    if (isFinalScene) primary["fade-out"] = 0.45;
    elements.push(primary);
  }
  if (motionType === "minimal_environmental_overlay" && asset.environment_overlay_url) {
    elements.push({
      id: `${scene.scene_id}_environment_overlay`,
      type: "image",
      src: cacheBustedAssetUrl(asset.environment_overlay_url),
      duration: -2,
      resize: "cover",
      "fade-in": 0.2,
      "fade-out": 0.2,
      cache: true,
      "z-index": 5,
      comment: "Approved transparent environmental overlay; opacity is encoded in the asset.",
    });
  }
  return elements;
}

function buildTransition(scene: JsonObject, isFinalScene: boolean): JsonObject | null {
  if (isFinalScene || scene.transition_out === "cut") return null;
  if (scene.transition_out === "crossfade") return { type: "xfade", style: "fade", duration: 0.3 };
  if (scene.transition_out === "fade") return { type: "xfade", style: "fade", duration: 0.45 };
  throw new RenderContractError(`${scene.scene_id}: TRANSITION_INVALID`);
}

function buildAudioElement(audio: JsonObject): JsonObject | null {
  if (!audio.enabled) return null;
  return {
    id: "background_audio",
    type: "audio",
    src: `${PRIVATE_ASSET_SCHEME}${audio.storage_bucket}/${audio.storage_path}`,
    duration: -2,
    loop: -1,
    // The user-approved quiet mix maps the stored 0.12 control value to 0.8x.
    volume: round3(numberValue(audio.volume, "BACKGROUND_AUDIO_VOLUME_INVALID") * (20 / 3)),
    "fade-in": 0.5,
    "fade-out": 0.7,
    cache: true,
    comment: `Approved background-audio asset ${audio.asset_id}`,
  };
}

function soundCuesForScene(renderInput: JsonObject, sceneId: string): JsonObject[] {
  return arrayValue(renderInput.sound_cues ?? [], "SOUND_CUES_INVALID")
    .map((entry) => objectValue(entry, "SOUND_CUE_INVALID"))
    .filter((cue) => cue.scene_id === sceneId)
    .sort((left, right) => Number(left.start_seconds) - Number(right.start_seconds));
}

function buildSceneSoundElements(renderInput: JsonObject, scene: JsonObject): JsonObject[] {
  const sceneId = stringValue(scene.scene_id, "SCENE_ID_MISSING");
  return soundCuesForScene(renderInput, sceneId).map((cue) => ({
    id: `${sceneId}_sfx_${cue.cue_id}`,
    type: "audio",
    src: cue.url,
    start: round3(numberValue(cue.start_seconds, "SOUND_START_INVALID")),
    volume: cue.volume,
    cache: true,
    comment: `Human-approved ${cue.source_type} ${cue.variant}; asset ${cue.asset_id}; actions ${cue.action_count ?? 1}`,
  }));
}

function buildExports(webhook: JsonObject): JsonObject[] | null {
  if (webhook.strategy === "none") return null;
  return [{ destinations: [{ id: webhook.connection_id }] }];
}

export function buildMoviePayload(renderInput: JsonObject): JsonObject {
  const assetIndex = validateRenderInput(renderInput);
  const story = objectValue(renderInput.story, "STORY_OBJECT_MISSING");
  const storyId = stringValue(story.story_id, "STORY_ID_MISSING");
  const storyScenes = arrayValue(story.scenes, "SCENES_ARRAY_MISSING").map((value) => objectValue(value, "SCENE_OBJECT_INVALID"));
  const scenes = storyScenes.map((scene, index) => {
    const sceneId = stringValue(scene.scene_id, "SCENE_ID_MISSING");
    const asset = assetIndex.get(sceneId);
    requireContract(asset, `${sceneId}: SCENE_ASSET_MISSING`);
    const rendered: JsonObject = {
      id: sceneId,
      comment: `Story ${storyId} scene ${scene.scene_number} (${scene.function}); source asset ${asset.asset_id}`,
      duration: scene.duration_seconds,
      "background-color": BACKGROUND_COLOR,
      cache: objectValue(renderInput.render_options, "RENDER_OPTIONS_MISSING").cache,
      elements: [
        ...(objectValue(renderInput.sprite_motion ?? { enabled: false }, "SPRITE_MOTION_INVALID").enabled
          ? [spriteBackgroundElement(renderInput, scene), ...buildSpriteMotionElements(renderInput, scene)]
          : buildVisualElements(scene, asset, index === storyScenes.length - 1)),
        ...buildDialogueElements(scene),
        ...buildSceneSoundElements(renderInput, scene),
      ],
    };
    const transition = buildTransition(scene, index === storyScenes.length - 1);
    if (transition) rendered.transition = transition;
    return rendered;
  });
  const movie: JsonObject = {
    id: renderInput.render_job_id,
    comment: `Moki & Luma render for ${storyId} revision ${renderInput.render_revision}`,
    resolution: "custom",
    width: CANVAS_WIDTH,
    height: CANVAS_HEIGHT,
    fps: OUTPUT_FPS,
    quality: "high",
    cache: objectValue(renderInput.render_options, "RENDER_OPTIONS_MISSING").cache,
    "client-data": {
      story_id: storyId,
      render_job_id: renderInput.render_job_id,
      render_idempotency_key: renderInput.render_idempotency_key,
      render_revision: renderInput.render_revision,
      template_version: TEMPLATE_VERSION,
      story_schema_version: story.schema_version,
      expected_duration_seconds: story.duration_seconds,
      requested_fps: OUTPUT_FPS,
      accepted_output_fps: [30, 60],
      scene_count: story.scene_count,
      expected_storage_bucket: "renders-public",
      expected_storage_path: `${storyId}/${renderInput.render_job_id}.mp4`,
      content_mode: story.content_mode ?? "evergreen",
      trend_id: story.trend_id ?? null,
      trend_score: story.trend_score ?? null,
      music_mode: objectValue(renderInput.background_audio, "BACKGROUND_AUDIO_MISSING").music_mode ?? "ORIGINAL_SAFE",
      sound_library_version: SOUND_LIBRARY_VERSION,
      legacy_sound_library_status: LEGACY_SOUND_LIBRARY_STATUS,
      sound_cues: arrayValue(renderInput.sound_cues ?? [], "SOUND_CUES_INVALID").map((entry) => {
        const cue = objectValue(entry, "SOUND_CUE_INVALID");
        return {
          cue_id: cue.cue_id,
          scene_id: cue.scene_id,
          motion_beat_id: cue.motion_beat_id,
          variant: cue.variant,
          action_count: cue.action_count ?? 1,
          source_type: cue.source_type,
          review_status: cue.review_status,
        };
      }),
      sprite_motion: renderInput.sprite_motion ?? { enabled: false },
      motion_contract: {
        mode: objectValue(renderInput.sprite_motion ?? { enabled: false }, "SPRITE_MOTION_INVALID").enabled ? "planar_layered_chroma_motion_v4" : "continuous_simple_motion",
        minimum_scene_coverage: 0.7,
        sfx_sync_tolerance_seconds: 0.15,
      },
    },
    scenes,
  };
  const audio = buildAudioElement(objectValue(renderInput.background_audio, "BACKGROUND_AUDIO_MISSING"));
  if (audio) movie.elements = [audio];
  const exports = buildExports(objectValue(renderInput.webhook, "WEBHOOK_MISSING"));
  if (exports) movie.exports = exports;
  return movie;
}

function stableStringify(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(stableStringify).join(",")}]`;
  if (value && typeof value === "object") {
    const entries = Object.entries(value as JsonObject).sort(([a], [b]) => a.localeCompare(b));
    return `{${entries.map(([key, entry]) => `${JSON.stringify(key)}:${stableStringify(entry)}`).join(",")}}`;
  }
  return JSON.stringify(value);
}

export async function sha256Hex(value: string): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

export async function stableUuid(seed: string): Promise<string> {
  const chars = (await sha256Hex(seed)).slice(0, 32).split("");
  chars[12] = "5";
  chars[16] = "8";
  const hex = chars.join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export type PrivateAssetSigner = (bucket: string, path: string, expiresInSeconds: number) => Promise<string>;

async function signPrivateAssetReferences(value: unknown, signer: PrivateAssetSigner): Promise<void> {
  if (Array.isArray(value)) {
    for (const item of value) await signPrivateAssetReferences(item, signer);
    return;
  }
  if (value === null || typeof value !== "object") return;
  const record = value as JsonObject;
  for (const [key, entry] of Object.entries(record)) {
    if (key === "src" && typeof entry === "string" && entry.startsWith(PRIVATE_ASSET_SCHEME)) {
      const identity = entry.slice(PRIVATE_ASSET_SCHEME.length);
      const separator = identity.indexOf("/");
      requireContract(separator > 0, "PRIVATE_ASSET_IDENTITY_INVALID");
      const bucket = identity.slice(0, separator);
      const path = identity.slice(separator + 1);
      requireContract(["assets-private", "audio-private"].includes(bucket), "PRIVATE_ASSET_BUCKET_INVALID");
      requireContract(path.length > 0 && !path.includes(".."), "PRIVATE_ASSET_PATH_INVALID");
      const signedUrl = await signer(bucket, path, 3600);
      requireContract(isHttpsUrl(signedUrl), "PRIVATE_ASSET_SIGNING_FAILED");
      record[key] = signedUrl;
    } else {
      await signPrivateAssetReferences(entry, signer);
    }
  }
}

export async function prepareRenderPayload(request: JsonObject, privateAssetSigner?: PrivateAssetSigner): Promise<JsonObject> {
  const sourceStory = objectValue(request.story, "STORY_OBJECT_MISSING");
  const spriteMotion = objectValue(request.sprite_motion ?? { enabled: false }, "SPRITE_MOTION_INVALID");
  const story = spriteMotion.enabled ? structuredClone(sourceStory) : sourceStory;
  if (spriteMotion.enabled) {
    const sequenceByScene = objectValue(spriteMotion.sequence_by_scene, "SPRITE_SEQUENCE_MAP_MISSING");
    for (const sceneValue of arrayValue(story.scenes, "SCENES_ARRAY_MISSING")) {
      const scene = objectValue(sceneValue, "SCENE_OBJECT_INVALID");
      const sceneId = stringValue(scene.scene_id, "SCENE_ID_MISSING");
      if (scene.motion_beats === undefined) {
        const sequence = String(sequenceByScene[sceneId]);
        const mapped = SPRITE_MOTION_ACTIONS[sequence];
        requireContract(mapped, `${sceneId}: SPRITE_MOTION_BEAT_MAPPING_MISSING`);
        scene.motion_beats = [{
          motion_beat_id: `${sceneId}_${mapped.action}_v4`,
          action: mapped.action,
          start_seconds: 0,
          duration_seconds: numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID"),
          repeat_count: mapped.repeat_count,
          continuous: true,
        }];
      }
    }
  }
  const storyId = stringValue(story.story_id, "STORY_ID_MISSING");
  const visibility = String(request.development_visibility ?? "manual_review_without_publishing");
  requireContract(ALLOWED_VISIBILITIES.has(visibility), "PUBLIC_VISIBILITY_FORBIDDEN");
  const revision = request.render_revision === undefined ? 1 : numberValue(request.render_revision, "RENDER_REVISION_INVALID");
  requireContract(Number.isInteger(revision) && revision >= 1, "RENDER_REVISION_INVALID");
  const operationSeed = `render:${storyId}:r${revision}:${TEMPLATE_VERSION}`;
  const renderIdempotencyKey = operationSeed;
  const renderJobId = await stableUuid(`render_job:${operationSeed}`);
  const renderOperationRequestId = await stableUuid(`render_operation:${operationSeed}`);
  const renderInput: JsonObject = {
    schema_version: "1.0",
    render_job_id: renderJobId,
    render_idempotency_key: renderIdempotencyKey,
    render_revision: revision,
    template_version: TEMPLATE_VERSION,
    story_record_status: request.story_record_status ?? "assets_ready",
    story,
    scene_assets: objectValue(request.sprite_motion ?? { enabled: false }, "SPRITE_MOTION_INVALID").enabled
      ? []
      : normalizeSceneAssetRows(request.scene_assets ?? request.scene_asset_rows),
    background_audio: request.background_audio ?? { enabled: false, music_mode: "ORIGINAL_SAFE" },
    sound_cues: request.sound_cues ?? [],
    webhook: request.webhook ?? { strategy: "none" },
    render_options: request.render_options ?? { quality: "high", cache: false, dialogue_mode: "speech_bubbles_only" },
    sprite_motion: spriteMotion,
  };
  const movie = buildMoviePayload(renderInput);
  const renderRequestHash = await sha256Hex(stableStringify(movie));
  requireContract(typeof privateAssetSigner === "function", "PRIVATE_ASSET_SIGNER_REQUIRED");
  await signPrivateAssetReferences(movie, privateAssetSigner);
  return {
    ok: true,
    development_visibility: visibility,
    render_job_id: renderJobId,
    render_operation_request_id: renderOperationRequestId,
    render_idempotency_key: renderIdempotencyKey,
    render_revision: revision,
    template_version: TEMPLATE_VERSION,
    render_request_hash: renderRequestHash,
    render_input: renderInput,
    movie,
  };
}
