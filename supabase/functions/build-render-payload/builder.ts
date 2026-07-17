export const TEMPLATE_VERSION = "json2video_moki_luma_v1";
export const CANVAS_WIDTH = 1080;
export const CANVAS_HEIGHT = 1920;
export const BACKGROUND_COLOR = "#F7F1E8";

const CANONICAL_REFERENCE_IDS = [
  "ref_moki_standard_v2",
  "ref_luma_standard_v2",
  "ref_couple_scale_v2",
];
const CHARACTER_IDS = ["cat_moki_01", "fox_luma_01"];
const ALLOWED_VISIBILITIES = new Set([
  "manual_review_without_publishing",
  "private",
  "unlisted",
]);

const ANCHORS: Record<string, { x: number; y: number; width: number }> = {
  upper_left: { x: 64, y: 140, width: 430 },
  upper_center: { x: 180, y: 130, width: 720 },
  upper_right: { x: 466, y: 140, width: 430 },
  middle_left: { x: 64, y: 610, width: 430 },
  middle_right: { x: 466, y: 610, width: 430 },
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
  requireContract([3, 4, 5].includes(story.scene_count as number), "SCENE_COUNT_INVALID");
  requireContract(typeof story.duration_seconds === "number" && story.duration_seconds >= 22 && story.duration_seconds <= 32, "STORY_DURATION_INVALID");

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
    const dialogue = arrayValue(scene.dialogue ?? [], "DIALOGUE_COUNT_INVALID").map((value) => objectValue(value, "DIALOGUE_OBJECT_INVALID"));
    requireContract(dialogue.length <= 2, "DIALOGUE_COUNT_INVALID");
    requireContract(dialogue.every((bubble, index) => bubble.bubble_order === index + 1), `${sceneId}: DIALOGUE_ORDER_INVALID`);
    const presentCharacters = new Set(
      arrayValue(scene.characters ?? [], "CHARACTERS_ARRAY_MISSING")
        .map((value) => objectValue(value, "CHARACTER_OBJECT_INVALID"))
        .filter((character) => character.visual_presence === "on_screen")
        .map((character) => String(character.character_id)),
    );
    for (const bubble of dialogue) {
      const text = stringValue(bubble.text, "DIALOGUE_TEXT_MISSING").trim();
      requireContract(wordCount(text) <= 12, "DIALOGUE_WORD_LIMIT_EXCEEDED");
      requireContract(typeof bubble.bubble_anchor === "string" && bubble.bubble_anchor in ANCHORS, "DIALOGUE_ANCHOR_INVALID");
      requireContract(presentCharacters.has(String(bubble.speaker_character_id)), "DIALOGUE_SPEAKER_NOT_ON_SCREEN");
    }
  }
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
  requireContract(typeof audio.enabled === "boolean", "BACKGROUND_AUDIO_ENABLED_FLAG_INVALID");
  if (audio.enabled) {
    requireContract(audio.asset_status === "approved", "BACKGROUND_AUDIO_NOT_APPROVED");
    requireContract(audio.storage_bucket === "audio-public", "BACKGROUND_AUDIO_BUCKET_INVALID");
    requireContract(isHttpsUrl(audio.url), "BACKGROUND_AUDIO_URL_INVALID");
    requireContract(typeof audio.volume === "number" && audio.volume >= 0 && audio.volume <= 0.25, "BACKGROUND_AUDIO_VOLUME_INVALID");
  }
  const webhook = objectValue(renderInput.webhook, "WEBHOOK_MISSING");
  requireContract(["none", "connection_id"].includes(String(webhook.strategy)), "WEBHOOK_STRATEGY_INVALID");
  if (webhook.strategy === "connection_id") stringValue(webhook.connection_id, "WEBHOOK_CONNECTION_ID_MISSING");
  const assets = normalizeSceneAssetRows(renderInput.scene_assets);
  return validateSceneAssets(story, assets);
}

function speakerPosition(scene: JsonObject, speakerId: string): string {
  for (const value of arrayValue(scene.characters ?? [], "CHARACTERS_ARRAY_MISSING")) {
    const character = objectValue(value, "CHARACTER_OBJECT_INVALID");
    if (character.character_id === speakerId) return String(character.screen_position ?? "center");
  }
  return "center";
}

function tailSide(scene: JsonObject, speakerId: string, anchor: string): string {
  const position = speakerPosition(scene, speakerId);
  if (["left", "split_left", "foreground"].includes(position)) return "left";
  if (["right", "split_right", "background"].includes(position)) return "right";
  if (anchor.endsWith("left")) return "left";
  if (anchor.endsWith("right")) return "right";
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

function bubbleHtml(text: string, accent: string, side: string, fontSize: number): string {
  let tailPosition = "left:calc(50% - 22px);";
  let innerTailPosition = "left:calc(50% - 16px);";
  if (side === "left") {
    tailPosition = "left:58px;";
    innerTailPosition = "left:64px;";
  } else if (side === "right") {
    tailPosition = "right:58px;";
    innerTailPosition = "right:64px;";
  }
  return "<!doctype html><html><head>" +
    "<meta charset='utf-8'>" +
    "<style>" +
    "@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@800&display=swap');" +
    "html,body{margin:0;width:100%;height:100%;background:transparent;overflow:hidden;}" +
    "body{display:flex;align-items:flex-start;justify-content:center;padding:0;box-sizing:border-box;}" +
    ".bubble{position:relative;width:100%;height:calc(100% - 34px);box-sizing:border-box;" +
    "display:flex;align-items:center;justify-content:center;text-align:center;padding:22px 28px;" +
    `background:#FFFDF9;border:6px solid ${accent};border-radius:32px;` +
    "box-shadow:0 8px 22px rgba(43,38,36,0.18);" +
    `font-family:'Nunito','Arial Rounded MT Bold',Arial,sans-serif;font-size:${fontSize}px;` +
    "font-weight:800;line-height:1.12;color:#2B2624;overflow-wrap:anywhere;}" +
    ".bubble:before{content:'';position:absolute;bottom:-30px;" +
    `${tailPosition}border-left:23px solid transparent;border-right:23px solid transparent;` +
    `border-top:30px solid ${accent};}` +
    ".bubble:after{content:'';position:absolute;bottom:-19px;" +
    `${innerTailPosition}border-left:17px solid transparent;border-right:17px solid transparent;` +
    "border-top:22px solid #FFFDF9;}" +
    "</style></head><body>" +
    `<div class='bubble'>${escapeHtml(text)}</div>` +
    "</body></html>";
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

function buildDialogueElements(scene: JsonObject): JsonObject[] {
  const dialogue = arrayValue(scene.dialogue ?? [], "DIALOGUE_COUNT_INVALID")
    .map((value) => objectValue(value, "DIALOGUE_OBJECT_INVALID"))
    .sort((a, b) => Number(a.bubble_order) - Number(b.bubble_order));
  const timing = dialogueTiming(dialogue.length, numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID"));
  return dialogue.map((bubble, index) => {
    const anchorName = stringValue(bubble.bubble_anchor, "DIALOGUE_ANCHOR_INVALID");
    const anchor = ANCHORS[anchorName];
    requireContract(anchor !== undefined, "DIALOGUE_ANCHOR_INVALID");
    const text = stringValue(bubble.text, "DIALOGUE_TEXT_MISSING").trim();
    const speakerId = stringValue(bubble.speaker_character_id, "DIALOGUE_SPEAKER_MISSING");
    const accent = ACCENT_COLORS[speakerId];
    requireContract(typeof accent === "string", "DIALOGUE_SPEAKER_INVALID");
    const bubbleTiming = timing[index];
    requireContract(bubbleTiming !== undefined, "DIALOGUE_TIMING_INVALID");
    const [start, duration] = bubbleTiming;
    return {
      id: `${scene.scene_id}_bubble_${bubble.bubble_order}`,
      type: "html",
      html: bubbleHtml(text, accent, tailSide(scene, speakerId, anchorName), bubbleFontSize(text, anchor.width)),
      position: "custom",
      x: anchor.x,
      y: anchor.y,
      width: anchor.width,
      height: bubbleHeight(text, anchor.width),
      start,
      duration,
      "fade-in": 0.15,
      "fade-out": 0.15,
      wait: 0.4,
      cache: true,
      "z-index": 20,
      comment: `Renderer-added dialogue for ${speakerId}; no text exists in source image.`,
    };
  });
}

function primaryImageElement(scene: JsonObject, asset: JsonObject): JsonObject {
  const element: JsonObject = {
    id: `${scene.scene_id}_primary_image`,
    type: "image",
    src: asset.primary_image_url,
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
      src: asset.alternate_image_url,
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
      src: asset.environment_overlay_url,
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
    src: audio.url,
    duration: -2,
    loop: -1,
    volume: audio.volume,
    "fade-in": 0.5,
    "fade-out": 0.7,
    cache: true,
    comment: `Approved background-audio asset ${audio.asset_id}`,
  };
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
        ...buildVisualElements(scene, asset, index === storyScenes.length - 1),
        ...buildDialogueElements(scene),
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
      scene_count: story.scene_count,
      expected_storage_bucket: "renders-public",
      expected_storage_path: `${storyId}/${renderInput.render_job_id}.mp4`,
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

export async function prepareRenderPayload(request: JsonObject): Promise<JsonObject> {
  const story = objectValue(request.story, "STORY_OBJECT_MISSING");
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
    scene_assets: normalizeSceneAssetRows(request.scene_assets ?? request.scene_asset_rows),
    background_audio: request.background_audio ?? { enabled: false },
    webhook: request.webhook ?? { strategy: "none" },
    render_options: request.render_options ?? { quality: "high", cache: true, dialogue_mode: "speech_bubbles_only" },
  };
  const movie = buildMoviePayload(renderInput);
  return {
    ok: true,
    development_visibility: visibility,
    render_job_id: renderJobId,
    render_operation_request_id: renderOperationRequestId,
    render_idempotency_key: renderIdempotencyKey,
    render_revision: revision,
    template_version: TEMPLATE_VERSION,
    render_request_hash: await sha256Hex(stableStringify(movie)),
    render_input: renderInput,
    movie,
  };
}
