export const PRODUCTION_CONTRACT = "continuous_motion_foley_v2";
export const CONTRACT_VERSION = "2.0";
const MAX_MUSIC_VOLUME = 0.20;

const RENDERABLE_SFX_KEYS = new Set([
  "kiss_soft_single",
  "kiss_soft_multiple",
  "hug_clothing_rustle",
  "door_close_interior",
  "door_open_interior",
  "footsteps_indoor_soft",
  "fabric_small_rustle",
  "sit_sofa_soft",
  "bed_blanket_move",
  "phone_pickup",
  "keys_jingle_light",
]);

type JsonObject = Record<string, unknown>;

export class ProductionV2Error extends Error {
  constructor(code: string) {
    super(code);
    this.name = "ProductionV2Error";
  }
}

function requireGate(condition: unknown, code: string): asserts condition {
  if (!condition) throw new ProductionV2Error(code);
}

function objectValue(value: unknown, code: string): JsonObject {
  requireGate(value !== null && typeof value === "object" && !Array.isArray(value), code);
  return value as JsonObject;
}

function arrayValue(value: unknown, code: string): unknown[] {
  requireGate(Array.isArray(value), code);
  return value;
}

function numberValue(value: unknown, code: string): number {
  requireGate(typeof value === "number" && Number.isFinite(value), code);
  return value;
}

function isHttpsUrl(value: unknown): value is string {
  if (typeof value !== "string" || !value.startsWith("https://")) return false;
  try {
    return Boolean(new URL(value).hostname);
  } catch {
    return false;
  }
}

function validateQa(event: JsonObject): void {
  const eventId = String(event.event_id ?? "unknown");
  const passes = arrayValue(event.qa_passes, `${eventId}: SFX_QA_THREE_PASSES_REQUIRED`).map((value) => objectValue(value, `${eventId}: SFX_QA_PASS_INVALID`));
  requireGate(passes.length === 3, `${eventId}: SFX_QA_THREE_PASSES_REQUIRED`);
  const criteria = ["semantic_match", "realism", "timing", "clean_audio", "mix_compatible"];
  passes.forEach((pass, index) => {
    requireGate(pass.pass_number === index + 1, `${eventId}: SFX_QA_PASS_ORDER_INVALID`);
    requireGate(pass.result === "pass", `${eventId}: SFX_QA_FAILED`);
    for (const criterion of criteria) {
      requireGate(pass[criterion] === true, `${eventId}: SFX_QA_${criterion.toUpperCase()}_FAILED`);
    }
  });
}

function motionIndex(request: JsonObject, sceneIds: string[]): Map<string, JsonObject> {
  const assets = arrayValue(request.motion_assets, "MOTION_ASSETS_ARRAY_MISSING").map((value) => objectValue(value, "MOTION_ASSET_INVALID"));
  requireGate(assets.length === sceneIds.length, "MOTION_ASSET_COUNT_MISMATCH");
  const index = new Map<string, JsonObject>();
  for (const asset of assets) {
    const sceneId = String(asset.scene_id ?? "");
    requireGate(sceneIds.includes(sceneId), "MOTION_ASSET_SCENE_INVALID");
    requireGate(!index.has(sceneId), "DUPLICATE_MOTION_ASSET_MAPPING");
    requireGate(asset.asset_status === "approved", `${sceneId}: MOTION_ASSET_NOT_APPROVED`);
    requireGate(asset.storage_bucket === "assets-public", `${sceneId}: MOTION_ASSET_BUCKET_INVALID`);
    requireGate(isHttpsUrl(asset.url), `${sceneId}: MOTION_ASSET_URL_INVALID`);
    requireGate(asset.contains_character_motion === true, `${sceneId}: CHARACTER_MOTION_MISSING`);
    requireGate(asset.muted === true, `${sceneId}: MOTION_CLIP_MUST_BE_MUTED`);
    requireGate(asset.qa_status === "passed", `${sceneId}: MOTION_ASSET_QA_NOT_PASSED`);
    index.set(sceneId, asset);
  }
  requireGate(sceneIds.every((sceneId) => index.has(sceneId)), "MOTION_ASSET_MAPPING_INCOMPLETE");
  return index;
}

function sfxIndex(request: JsonObject, durations: Map<string, number>): Map<string, JsonObject[]> {
  const events = arrayValue(request.sound_effects, "SOUND_EFFECTS_ARRAY_MISSING").map((value) => objectValue(value, "SFX_EVENT_INVALID"));
  const index = new Map<string, JsonObject[]>([...durations.keys()].map((sceneId) => [sceneId, []]));
  const eventIds = new Set<string>();
  for (const event of events) {
    const eventId = String(event.event_id ?? "");
    requireGate(eventId.length > 0, "SFX_EVENT_ID_MISSING");
    requireGate(!eventIds.has(eventId), "DUPLICATE_SFX_EVENT_ID");
    eventIds.add(eventId);
    const sceneId = String(event.scene_id ?? "");
    requireGate(durations.has(sceneId), `${eventId}: SFX_SCENE_INVALID`);
    requireGate(RENDERABLE_SFX_KEYS.has(String(event.sfx_key)), `${eventId}: SFX_KEY_INVALID_OR_CANONICALLY_SILENT`);
    requireGate(event.asset_status === "approved", `${eventId}: SFX_ASSET_NOT_APPROVED`);
    requireGate(event.storage_bucket === "audio-public", `${eventId}: SFX_BUCKET_INVALID`);
    requireGate(isHttpsUrl(event.url), `${eventId}: SFX_URL_INVALID`);
    const start = numberValue(event.start_seconds, `${eventId}: SFX_START_INVALID`);
    const duration = numberValue(event.duration_seconds, `${eventId}: SFX_DURATION_INVALID`);
    const volume = numberValue(event.volume, `${eventId}: SFX_VOLUME_INVALID`);
    const sceneDuration = durations.get(sceneId)!;
    requireGate(start >= 0 && start < sceneDuration, `${eventId}: SFX_START_INVALID`);
    requireGate(duration > 0 && duration <= 8, `${eventId}: SFX_DURATION_INVALID`);
    requireGate(start + duration <= sceneDuration + 0.001, `${eventId}: SFX_EXCEEDS_SCENE`);
    requireGate(volume >= 0 && volume <= 1, `${eventId}: SFX_VOLUME_INVALID`);
    validateQa(event);
    index.get(sceneId)!.push(event);
  }
  for (const eventsForScene of index.values()) {
    eventsForScene.sort((a, b) => Number(a.start_seconds) - Number(b.start_seconds) || String(a.event_id).localeCompare(String(b.event_id)));
  }
  return index;
}

function motionElement(sceneId: string, asset: JsonObject, finalScene: boolean): JsonObject {
  const element: JsonObject = {
    id: `${sceneId}_continuous_motion`,
    type: "video",
    src: asset.url,
    duration: -2,
    resize: "cover",
    muted: true,
    cache: true,
    "z-index": 0,
    comment: `Approved continuous character-motion asset ${asset.asset_id}; source audio muted for deterministic Foley mix.`,
  };
  if (finalScene) element["fade-out"] = 0.45;
  return element;
}

function sfxElement(event: JsonObject): JsonObject {
  return {
    id: `sfx_${event.event_id}`,
    type: "audio",
    src: event.url,
    start: Math.round(Number(event.start_seconds) * 1000) / 1000,
    duration: Math.round(Number(event.duration_seconds) * 1000) / 1000,
    volume: event.volume,
    "fade-in": 0.015,
    "fade-out": 0.025,
    cache: true,
    comment: `Canonical Foley ${event.sfx_key} using approved asset ${event.asset_id} after 3/3 QA passes.`,
  };
}

export function applyProductionV2(request: JsonObject): JsonObject {
  requireGate(request.contract_version === CONTRACT_VERSION, "PRODUCTION_CONTRACT_VERSION_INVALID");
  requireGate(request.production_contract === PRODUCTION_CONTRACT, "PRODUCTION_CONTRACT_INVALID");

  const renderInput = objectValue(request.render_input, "RENDER_INPUT_MISSING");
  const story = objectValue(renderInput.story, "STORY_OBJECT_MISSING");
  const storyScenes = arrayValue(story.scenes, "SCENES_ARRAY_MISSING").map((value) => objectValue(value, "SCENE_OBJECT_INVALID"));
  const sceneIds = storyScenes.map((scene) => String(scene.scene_id));
  const durations = new Map(storyScenes.map((scene) => [String(scene.scene_id), numberValue(scene.duration_seconds, "SCENE_DURATION_INVALID")]));

  const backgroundAudio = objectValue(renderInput.background_audio, "BACKGROUND_AUDIO_MISSING");
  if (backgroundAudio.enabled === true) {
    requireGate(numberValue(backgroundAudio.volume, "BACKGROUND_AUDIO_VOLUME_INVALID") <= MAX_MUSIC_VOLUME, "MUSIC_BED_TOO_LOUD_FOR_FOLEY");
  }

  const motions = motionIndex(request, sceneIds);
  const effects = sfxIndex(request, durations);
  const baseMovie = structuredClone(objectValue(request.base_movie, "BASE_MOVIE_MISSING"));
  const renderedScenes = arrayValue(baseMovie.scenes, "BASE_MOVIE_SCENES_MISSING").map((value) => objectValue(value, "BASE_MOVIE_SCENE_INVALID"));
  requireGate(renderedScenes.length === sceneIds.length, "BASE_MOVIE_SCENE_COUNT_MISMATCH");

  renderedScenes.forEach((scene, index) => {
    const sceneId = String(scene.id ?? "");
    requireGate(sceneId === sceneIds[index], `${sceneId || 'unknown'}: BASE_MOVIE_SCENE_ORDER_INVALID`);
    const existing = arrayValue(scene.elements, `${sceneId}: BASE_MOVIE_ELEMENTS_MISSING`).map((value) => objectValue(value, `${sceneId}: BASE_MOVIE_ELEMENT_INVALID`));
    const retained = existing.filter((element) => element.type !== "image" && element.type !== "video");
    scene.elements = [
      motionElement(sceneId, motions.get(sceneId)!, index === renderedScenes.length - 1),
      ...retained,
      ...effects.get(sceneId)!.map(sfxElement),
    ];
    scene.comment = `${String(scene.comment ?? "")}; ${PRODUCTION_CONTRACT} enforced`;
  });

  const clientData = objectValue(baseMovie["client-data"] ?? {}, "CLIENT_DATA_INVALID");
  clientData.production_contract = PRODUCTION_CONTRACT;
  clientData.production_contract_version = CONTRACT_VERSION;
  clientData.continuous_motion_scene_count = motions.size;
  clientData.foley_event_count = [...effects.values()].reduce((sum, values) => sum + values.length, 0);
  clientData.foley_qa_required_passes = 3;
  baseMovie["client-data"] = clientData;

  return {
    ok: true,
    production_contract: PRODUCTION_CONTRACT,
    contract_version: CONTRACT_VERSION,
    movie: baseMovie,
  };
}
