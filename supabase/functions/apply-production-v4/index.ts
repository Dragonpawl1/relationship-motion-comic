type JsonObject = Record<string, unknown>;

const JSON_HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "no-store",
};
const CONTRACT_VERSION = "4.0";
const CONTRACT = "planar_layered_motion_foley_music_v4";
const ASSET_HOST = "tkpwkhxtgyksuqbdpufx.supabase.co";
const MOTION_PREFIX = "/storage/v1/object/public/assets-public/motion/v4/";
const BACKGROUND_PREFIX = "/storage/v1/object/public/assets-public/motion/v2/backgrounds/";
const BUBBLE_PREFIX = "/storage/v1/object/public/assets-public/templates/bubbles/comic_black_white_v1/";
const MUSIC_PREFIX = "/storage/v1/object/public/audio-public/music/v4/";
const FOLEY_PREFIX = "/storage/v1/object/public/audio-public/foley/v4/";
const EXPECTED_MOTION_FILE: Record<string, string> = {
  scene_1: "moki-walk.mp4",
  scene_2: "luma-wait-wave.mp4",
  scene_3: "couple-hug.mp4",
};
const EXPECTED_BACKGROUND_FILE: Record<string, string> = {
  scene_1: "apartment_entrance.png",
  scene_2: "apartment_entrance.png",
  scene_3: "living_room.png",
};

class ContractError extends Error {
  readonly code: string;

  constructor(code: string) {
    super(code);
    this.code = code;
  }
}

function requireContract(condition: unknown, code: string): asserts condition {
  if (!condition) throw new ContractError(code);
}

function objectValue(value: unknown, code: string): JsonObject {
  requireContract(value !== null && typeof value === "object" && !Array.isArray(value), code);
  return value as JsonObject;
}

function arrayValue(value: unknown, code: string): unknown[] {
  requireContract(Array.isArray(value), code);
  return value;
}

function trustedAssetUrl(value: unknown, prefix: string, code: string): string {
  requireContract(typeof value === "string", code);
  const url = new URL(value);
  requireContract(url.protocol === "https:" && url.hostname === ASSET_HOST && url.pathname.startsWith(prefix), code);
  return value;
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

function validateBaseMovie(movie: JsonObject): JsonObject[] {
  requireContract(movie.width === 1080 && movie.height === 1920, "MOVIE_DIMENSIONS_INVALID");
  const scenes = arrayValue(movie.scenes, "MOVIE_SCENES_MISSING").map((entry) => objectValue(entry, "MOVIE_SCENE_INVALID"));
  requireContract(scenes.length === 3, "MOVIE_SCENE_COUNT_INVALID");

  for (const [index, scene] of scenes.entries()) {
    const sceneId = `scene_${index + 1}`;
    requireContract(scene.id === sceneId, `${sceneId}: SCENE_ORDER_INVALID`);
    requireContract(scene.duration === 4, `${sceneId}: SCENE_DURATION_INVALID`);
    const elements = arrayValue(scene.elements, `${sceneId}: ELEMENTS_MISSING`).map((entry) => objectValue(entry, `${sceneId}: ELEMENT_INVALID`));
    const backgrounds = elements.filter((element) => element.type === "image" && element["z-index"] === 0);
    requireContract(backgrounds.length === 1, `${sceneId}: BACKGROUND_LAYER_REQUIRED`);
    const backgroundUrl = trustedAssetUrl(backgrounds[0].src, BACKGROUND_PREFIX, `${sceneId}: BACKGROUND_URL_INVALID`);
    requireContract(new URL(backgroundUrl).pathname.endsWith(`/${EXPECTED_BACKGROUND_FILE[sceneId]}`), `${sceneId}: BACKGROUND_ACTION_MISMATCH`);

    const motions = elements.filter((element) => element.type === "video" && element["z-index"] === 5);
    requireContract(motions.length === 1, `${sceneId}: CHARACTER_MOTION_LAYER_REQUIRED`);
    const motion = motions[0];
    const motionUrl = trustedAssetUrl(motion.src, MOTION_PREFIX, `${sceneId}: MOTION_URL_INVALID`);
    requireContract(new URL(motionUrl).pathname.endsWith(`/${EXPECTED_MOTION_FILE[sceneId]}`), `${sceneId}: MOTION_ACTION_MISMATCH`);
    requireContract(motion.loop === -1 && (motion.volume === 0 || motion.muted === true), `${sceneId}: MOTION_MUST_BE_MUTED_AND_LOOPED`);
    const chroma = objectValue(motion["chroma-key"], `${sceneId}: CHROMA_KEY_REQUIRED`);
    requireContract(chroma.color === "#00B140" && chroma.similarity === 0.18 && chroma.blend === 0.06, `${sceneId}: CHROMA_KEY_INVALID`);

    const bubbleShapes = elements.filter((element) => typeof element.id === "string" && element.id.endsWith("_shape"));
    const bubbleTexts = elements.filter((element) => typeof element.id === "string" && /^scene_\d+_bubble_\d+$/.test(element.id));
    requireContract(bubbleShapes.length === bubbleTexts.length, `${sceneId}: BUBBLE_SHAPE_TEXT_MISMATCH`);
    for (const text of bubbleTexts) {
      const shape = bubbleShapes.find((candidate) => candidate.id === `${text.id}_shape`);
      requireContract(shape !== undefined, `${sceneId}: BUBBLE_PAIR_INVALID`);
      trustedAssetUrl(shape.src, BUBBLE_PREFIX, `${sceneId}: BUBBLE_TEMPLATE_INVALID`);
      requireContract(shape.type === "image" && shape["z-index"] === 20, `${sceneId}: BUBBLE_SHAPE_STYLE_INVALID`);
      const settings = objectValue(text.settings, `${sceneId}: BUBBLE_TEXT_SETTINGS_MISSING`);
      requireContract(
        text.type === "text" && text["z-index"] === 22
          && settings["font-family"] === "Nunito" && settings["font-weight"] === "800"
          && settings.color === "#111111" && settings["background-color"] === "rgba(255,255,255,0)"
          && settings.border === "0px solid transparent",
        `${sceneId}: BUBBLE_TEXT_STYLE_INVALID`,
      );
    }
    requireContract(
      elements.filter((element) => element.type === "image").every((element) => element["z-index"] === 0 || bubbleShapes.includes(element)),
      `${sceneId}: UNAPPROVED_IMAGE_LAYER`,
    );
    requireContract(elements.filter((element) => element.type === "video").length === 1, `${sceneId}: UNAPPROVED_VIDEO_LAYER`);
  }
  const total = scenes.reduce((sum, scene) => sum + Number(scene.duration), 0);
  requireContract(total === 12, "MOVIE_DURATION_INVALID");
  return scenes;
}

function validateMusic(movie: JsonObject): void {
  const elements = arrayValue(movie.elements, "BACKGROUND_MUSIC_REQUIRED").map((entry) => objectValue(entry, "MOVIE_ELEMENT_INVALID"));
  const tracks = elements.filter((element) => element.id === "background_audio" && element.type === "audio");
  requireContract(tracks.length === 1, "EXACTLY_ONE_BACKGROUND_MUSIC_TRACK_REQUIRED");
  const music = tracks[0];
  trustedAssetUrl(music.src, MUSIC_PREFIX, "BACKGROUND_MUSIC_URL_INVALID");
  requireContract(music.loop === -1 && typeof music.volume === "number" && music.volume >= 0.04 && music.volume <= 0.18, "BACKGROUND_MUSIC_MIX_INVALID");
}

function appendFoley(scenes: JsonObject[], rawEffects: unknown): number {
  const effects = arrayValue(rawEffects, "FOLEY_EVENTS_MISSING").map((entry) => objectValue(entry, "FOLEY_EVENT_INVALID"));
  requireContract(effects.length >= 4, "FOLEY_EVENT_COVERAGE_INCOMPLETE");
  const seenIds = new Set<string>();
  const requiredScenes = new Set(["scene_1", "scene_2", "scene_3"]);

  for (const effect of effects) {
    requireContract(typeof effect.event_id === "string" && !seenIds.has(effect.event_id), "FOLEY_EVENT_ID_INVALID");
    seenIds.add(effect.event_id);
    requireContract(typeof effect.scene_id === "string" && requiredScenes.has(effect.scene_id), "FOLEY_SCENE_INVALID");
    const sceneIndex = Number(String(effect.scene_id).split("_")[1]) - 1;
    const scene = scenes[sceneIndex];
    requireContract(scene !== undefined, "FOLEY_SCENE_INVALID");
    const qaPasses = arrayValue(effect.qa_passes, "FOLEY_3X_QA_REQUIRED").map((entry) => objectValue(entry, "FOLEY_QA_PASS_INVALID"));
    requireContract(qaPasses.length === 3 && qaPasses.every((pass, index) =>
      pass.pass_number === index + 1 && pass.result === "pass"
        && pass.semantic_match === true && pass.realism === true && pass.timing === true
        && pass.clean_audio === true && pass.mix_compatible === true
    ), "FOLEY_3X_QA_REQUIRED");
    const source = trustedAssetUrl(effect.url, FOLEY_PREFIX, "FOLEY_URL_INVALID");
    requireContract(typeof effect.start_seconds === "number" && effect.start_seconds >= 0 && effect.start_seconds < Number(scene.duration), "FOLEY_START_INVALID");
    requireContract(typeof effect.duration_seconds === "number" && effect.duration_seconds > 0
      && effect.start_seconds + effect.duration_seconds <= Number(scene.duration), "FOLEY_DURATION_INVALID");
    requireContract(typeof effect.volume === "number" && effect.volume >= 0.08 && effect.volume <= 0.55, "FOLEY_VOLUME_INVALID");
    const elements = arrayValue(scene.elements, "MOVIE_SCENE_ELEMENTS_MISSING");
    elements.push({
      id: `${effect.scene_id}_sfx_${effect.event_id}`,
      type: "audio",
      src: source,
      start: effect.start_seconds,
      duration: effect.duration_seconds,
      volume: effect.volume,
      cache: true,
      comment: `3x-QA-passed Foley ${effect.sfx_key ?? "event"}`,
    });
  }
  requireContract(requiredScenes.size === new Set(effects.map((effect) => String(effect.scene_id))).size, "FOLEY_REQUIRED_PER_SCENE");
  const keys = new Set(effects.map((effect) => String(effect.sfx_key)));
  for (const required of ["walking_soft", "waiting_foot_tap_soft", "clothing_rustle", "hug_fabric_soft"]) {
    requireContract(keys.has(required), `FOLEY_ACTION_MISSING:${required}`);
  }
  return effects.length;
}

function response(status: number, body: JsonObject): Response {
  return new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });
}

Deno.serve(async (request: Request) => {
  if (request.method !== "POST") return response(405, { ok: false, error_code: "METHOD_NOT_ALLOWED" });
  if (!backendSecretFromApiKey(request)) return response(403, { ok: false, error_code: "BACKEND_SECRET_REQUIRED" });
  try {
    const body = objectValue(await request.json(), "REQUEST_OBJECT_REQUIRED");
    requireContract(body.contract_version === CONTRACT_VERSION && body.production_contract === CONTRACT, "PRODUCTION_CONTRACT_INVALID");
    const movie = structuredClone(objectValue(body.base_movie, "BASE_MOVIE_MISSING"));
    const scenes = validateBaseMovie(movie);
    validateMusic(movie);
    const foleyCount = appendFoley(scenes, body.sound_effects);
    const clientData = objectValue(movie["client-data"], "CLIENT_DATA_MISSING");
    clientData.production_contract = CONTRACT;
    clientData.production_contract_version = CONTRACT_VERSION;
    clientData.layer_model = "background_plus_planar_character_motion_plus_bubbles";
    clientData.foley_event_count = foleyCount;
    clientData.music_required = true;
    return response(200, { ok: true, contract_version: CONTRACT_VERSION, production_contract: CONTRACT, movie });
  } catch (error) {
    if (error instanceof ContractError) return response(422, { ok: false, error_code: error.code });
    if (error instanceof SyntaxError) return response(400, { ok: false, error_code: "INVALID_JSON" });
    console.error("apply-production-v4 failed", error instanceof Error ? error.name : "UnknownError");
    return response(500, { ok: false, error_code: "INTERNAL_ERROR" });
  }
});
