type JsonObject = Record<string, unknown>;

const JSON_HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "no-store",
};
const CONTRACT_VERSION = "13.0";
const CONTRACT = "five_profile_rotation_end_to_end_60fps_private_assets_v13";
const ASSET_HOST = "tkpwkhxtgyksuqbdpufx.supabase.co";
const MOTION_PREFIX_BY_SCENE: Record<string, string> = {
  scene_1: "/storage/v1/object/sign/assets-private/motion/v11/",
  scene_2: "/storage/v1/object/sign/assets-private/motion/v11/",
  scene_3: "/storage/v1/object/sign/assets-private/motion/v11/",
};
const BACKGROUND_PREFIX = "/storage/v1/object/public/assets-public/motion/v2/backgrounds/";
const MUSIC_PREFIX = "/storage/v1/object/sign/audio-private/music/v5/";
const FOLEY_PREFIX = "/storage/v1/object/sign/audio-private/foley/v4/";
const FOLEY_PRIVATE_PATH: Record<string, string> = {
  walking_soft: "foley/v4/walking-in-socks.mp3",
  waiting_foot_tap_soft: "foley/v4/waiting-foot-taps-v9.mp3",
  clothing_rustle: "foley/v4/clothing-rustle.mp3",
  hug_fabric_soft: "foley/v4/clothing-rustle.mp3",
};
const EXPECTED_MOTION_FILE: Record<string, string> = {
  scene_1: "moki-walk.mp4",
  scene_2: "luma-wait-wave.mp4",
  scene_3: "couple-hug.mp4",
};
const EXPECTED_BACKGROUND_BY_PROFILE: Record<string, Record<string, string>> = {
  waiting_by_the_door: { scene_1: "apartment_entrance.png", scene_2: "apartment_entrance.png", scene_3: "living_room.png" },
  kitchen_homecoming: { scene_1: "kitchen.png", scene_2: "kitchen.png", scene_3: "kitchen.png" },
  living_room_reunion: { scene_1: "living_room.png", scene_2: "living_room.png", scene_3: "living_room.png" },
  kitchen_to_living_reunion: { scene_1: "kitchen.png", scene_2: "kitchen.png", scene_3: "living_room.png" },
  doorway_to_kitchen_reunion: { scene_1: "apartment_entrance.png", scene_2: "apartment_entrance.png", scene_3: "kitchen.png" },
};
const FOLEY_RENDER_VOLUME: Record<string, number> = {
  walking_soft: 1.2,
  waiting_foot_tap_soft: 0.9,
  clothing_rustle: 1.0,
  hug_fabric_soft: 1.4,
};
const EXPECTED_GEOMETRY: Record<string, { x: number; y: number; width: number; height: number }> = {
  scene_1: { x: 248, y: 918, width: 778, height: 778 },
  scene_2: { x: 151, y: 918, width: 778, height: 778 },
  scene_3: { x: 151, y: 918, width: 778, height: 778 },
};
const EXPECTED_HEAD_ANCHOR: Record<string, Record<string, { x: number; y: number }>> = {
  scene_1: { cat_moki_01: { x: 637, y: 1152 } },
  scene_2: { fox_luma_01: { x: 540, y: 1152 } },
  scene_3: {
    cat_moki_01: { x: 346, y: 1171 },
    fox_luma_01: { x: 702, y: 1171 },
  },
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
  requireContract(
    url.protocol === "https:" && url.hostname === ASSET_HOST && url.pathname.startsWith(prefix)
      && (prefix.includes("/object/sign/") ? url.searchParams.has("token") : true),
    code,
  );
  return value;
}

export function normalizeSignedAssetUrl(
  supabaseUrl: string,
  value: unknown,
  prefix: string,
  code = "FOLEY_PRIVATE_SIGNING_FAILED",
): string {
  requireContract(typeof value === "string" && value.length > 0, code);
  let base: URL;
  let signed: URL;
  try {
    base = new URL(supabaseUrl);
    const canonicalValue = value.startsWith("/object/sign/") ? `/storage/v1${value}` : value;
    signed = new URL(canonicalValue, base);
  } catch {
    throw new ContractError(code);
  }
  requireContract(
    base.protocol === "https:"
      && base.hostname === ASSET_HOST
      && signed.origin === base.origin
      && signed.pathname.startsWith(prefix)
      && signed.searchParams.has("token"),
    code,
  );
  return signed.toString();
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

async function loadApprovedFoley(storyId: string): Promise<unknown> {
  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  requireContract(typeof supabaseUrl === "string" && typeof serviceKey === "string", "FOLEY_GATE_CONFIGURATION_MISSING");
  const response = await fetch(`${supabaseUrl}/rest/v1/rpc/build_production_gate_inputs_v3`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      apikey: serviceKey,
      Authorization: `Bearer ${serviceKey}`,
    },
    body: JSON.stringify({ p_story_id: storyId }),
  });
  requireContract(response.ok, "FOLEY_GATE_REQUEST_FAILED");
  const payload = await response.json();
  const gate = objectValue(Array.isArray(payload) ? payload[0] : payload, "FOLEY_GATE_RESPONSE_INVALID");
  requireContract(gate.ok === true && gate.story_id === storyId, "FOLEY_GATE_RESPONSE_INVALID");
  const effects = arrayValue(gate.sound_effects, "FOLEY_GATE_RESPONSE_INVALID")
    .map((entry) => structuredClone(objectValue(entry, "FOLEY_EVENT_INVALID")));
  for (const effect of effects) {
    const path = FOLEY_PRIVATE_PATH[String(effect.sfx_key)];
    requireContract(typeof path === "string", `FOLEY_PRIVATE_PATH_MISSING:${String(effect.sfx_key)}`);
    const signedResponse = await fetch(`${supabaseUrl}/storage/v1/object/sign/audio-private/${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        apikey: serviceKey,
        Authorization: `Bearer ${serviceKey}`,
      },
      body: JSON.stringify({ expiresIn: 3600 }),
    });
    requireContract(signedResponse.ok, "FOLEY_PRIVATE_SIGNING_FAILED");
    const signedPayload = objectValue(await signedResponse.json(), "FOLEY_PRIVATE_SIGNING_FAILED");
    effect.url = normalizeSignedAssetUrl(
      supabaseUrl,
      signedPayload.signedURL ?? signedPayload.signedUrl,
      FOLEY_PREFIX,
    );
  }
  return effects;
}

function validateBaseMovie(movie: JsonObject): JsonObject[] {
  requireContract(movie.width === 1080 && movie.height === 1920, "MOVIE_DIMENSIONS_INVALID");
  requireContract(movie.fps === 60, "MOVIE_FPS_INVALID");
  const scenes = arrayValue(movie.scenes, "MOVIE_SCENES_MISSING").map((entry) => objectValue(entry, "MOVIE_SCENE_INVALID"));
  requireContract(scenes.length === 3, "MOVIE_SCENE_COUNT_INVALID");
  const clientData = objectValue(movie["client-data"], "CLIENT_DATA_MISSING");
  const profileId = String(clientData.production_profile_id ?? "");
  const expectedBackground = EXPECTED_BACKGROUND_BY_PROFILE[profileId];
  requireContract(expectedBackground !== undefined, "PRODUCTION_PROFILE_NOT_RELEASED");

  for (const [index, scene] of scenes.entries()) {
    const sceneId = `scene_${index + 1}`;
    requireContract(scene.id === sceneId, `${sceneId}: SCENE_ORDER_INVALID`);
    requireContract(scene.duration === 4, `${sceneId}: SCENE_DURATION_INVALID`);
    const elements = arrayValue(scene.elements, `${sceneId}: ELEMENTS_MISSING`).map((entry) => objectValue(entry, `${sceneId}: ELEMENT_INVALID`));
    const backgrounds = elements.filter((element) => element.type === "image" && element["z-index"] === 0);
    requireContract(backgrounds.length === 1, `${sceneId}: BACKGROUND_LAYER_REQUIRED`);
    const backgroundUrl = trustedAssetUrl(backgrounds[0].src, BACKGROUND_PREFIX, `${sceneId}: BACKGROUND_URL_INVALID`);
    requireContract(new URL(backgroundUrl).pathname.endsWith(`/${expectedBackground[sceneId]}`), `${sceneId}: BACKGROUND_ACTION_MISMATCH`);

    const motions = elements.filter((element) => element.type === "video" && element["z-index"] === 5);
    requireContract(motions.length === 1, `${sceneId}: CHARACTER_MOTION_LAYER_REQUIRED`);
    const motion = motions[0];
    const motionUrl = trustedAssetUrl(motion.src, MOTION_PREFIX_BY_SCENE[sceneId], `${sceneId}: MOTION_URL_INVALID`);
    requireContract(new URL(motionUrl).pathname.endsWith(`/${EXPECTED_MOTION_FILE[sceneId]}`), `${sceneId}: MOTION_ACTION_MISMATCH`);
    requireContract(motion.loop === undefined && motion.duration === 4 && (motion.volume === 0 || motion.muted === true), `${sceneId}: MOTION_MUST_BE_MUTED_SINGLE_PLAY`);
    const geometry = EXPECTED_GEOMETRY[sceneId];
    requireContract(motion.x === geometry.x && motion.y === geometry.y && motion.width === geometry.width && motion.height === geometry.height, `${sceneId}: CHARACTER_SAFE_AREA_INVALID`);
    if (sceneId === "scene_1") {
      const keyframes = arrayValue(motion.keyframes, `${sceneId}: MOTION_KEYFRAMES_REQUIRED`).map((entry) => objectValue(entry, `${sceneId}: MOTION_KEYFRAME_INVALID`));
      requireContract(
        keyframes.length === 2
          && keyframes[0].x === 248 && keyframes[1].x === 54
          && keyframes.every((keyframe) => keyframe.easing === "linear")
          && keyframes.every((keyframe) => ["time", "x", "y", "easing"].every((key) => key in keyframe))
          && keyframes.every((keyframe) => !("width" in keyframe) && !("height" in keyframe) && !("scale" in keyframe) && !("zoom" in keyframe)),
        `${sceneId}: MOTION_SAFE_PATH_INVALID`,
      );
    }
    requireContract(sceneId !== "scene_3" || motion.keyframes === undefined, `${sceneId}: CHARACTER_SCALE_ANIMATION_FORBIDDEN`);
    const chroma = objectValue(motion["chroma-key"], `${sceneId}: CHROMA_KEY_REQUIRED`);
    requireContract(chroma.color === "#00B140" && chroma.similarity === 0.16 && chroma.blend === 0, `${sceneId}: CHROMA_KEY_INVALID`);

    const names = elements.filter((element) => typeof element.id === "string" && /^scene_\d+_dialogue_\d+_name$/.test(element.id));
    const lines = elements.filter((element) => typeof element.id === "string" && /^scene_\d+_dialogue_\d+_line_[123]$/.test(element.id));
    requireContract(elements.every((element) => element.type !== "html"), `${sceneId}: SPEECH_BUBBLE_FORBIDDEN`);
    requireContract(
      elements.every((element) => typeof element.id !== "string" || !element.id.includes("_bubble_") && !element.id.endsWith("_shape")),
      `${sceneId}: SPEECH_BUBBLE_FORBIDDEN`,
    );
    for (const name of names) {
      const settings = objectValue(name.settings, `${sceneId}: DIALOGUE_NAME_SETTINGS_MISSING`);
      const groupId = String(name.id).replace(/_name$/, "");
      const groupLines = lines.filter((line) => String(line.id).startsWith(`${groupId}_line_`));
      requireContract(groupLines.length >= 2 && groupLines.length <= 3, `${sceneId}: KINETIC_DIALOGUE_LINE_COUNT_INVALID`);
      requireContract(
        name.type === "text" && name["z-index"] === 22
          && name["fade-in"] === 0.18 && name["fade-out"] === 0.2
          && settings["font-family"] === "Nunito" && settings["font-weight"] === "900"
          && settings.color === "#2A1A12" && settings.border === "4px solid #2A1A12"
          && settings["border-radius"] === "36px" && Number(name.y) === 190,
        `${sceneId}: DIALOGUE_NAME_STYLE_INVALID`,
      );
      if (name.text === "MOKI") {
        requireContract(settings["background-color"] === "#F8A833", `${sceneId}: MOKI_LABEL_COLOR_INVALID`);
      } else if (name.text === "LUMA") {
        requireContract(settings["background-color"] === "#FDA3A2", `${sceneId}: LUMA_LABEL_COLOR_INVALID`);
      } else {
        throw new ContractError(`${sceneId}: DIALOGUE_SPEAKER_LABEL_INVALID`);
      }
      const sortedLines = groupLines.sort((left, right) => Number(left.start) - Number(right.start));
      requireContract(sortedLines.every((line, lineIndex) => {
        const lineSettings = objectValue(line.settings, `${sceneId}: KINETIC_DIALOGUE_SETTINGS_MISSING`);
        const expectedColor = lineIndex === Math.floor(sortedLines.length / 2) ? "#FF6B61" : "#0B1F59";
        return line.type === "text" && line["z-index"] === 22
          && line["fade-in"] === 0.18 && line["fade-out"] === 0.2
          && Number(line.start) > Number(name.start)
          && Number(line.x) >= 54 && Number(line.y) === 280 + lineIndex * 88
          && Number(line.x) + Number(line.width) <= 1026
          && Number(line.y) + Number(line.height) <= 1805
          && lineSettings["font-family"] === "Nunito" && lineSettings["font-weight"] === "900"
          && lineSettings["background-color"] === "rgba(255,255,255,0)"
          && lineSettings.border === "0px solid transparent"
          && lineSettings.color === expectedColor;
      }), `${sceneId}: KINETIC_DIALOGUE_STYLE_INVALID`);
      requireContract(sortedLines.every((line, lineIndex) => lineIndex === 0 || Number(line.start) > Number(sortedLines[lineIndex - 1].start)), `${sceneId}: KINETIC_DIALOGUE_STAGGER_INVALID`);
      const spatiallySortedLines = [...groupLines].sort((left, right) => Number(left.y) - Number(right.y));
      requireContract(
        spatiallySortedLines.every((line, lineIndex) =>
          lineIndex === 0 ||
          Number(spatiallySortedLines[lineIndex - 1].y) + Number(spatiallySortedLines[lineIndex - 1].height) <= Number(line.y)
        ),
        `${sceneId}: KINETIC_DIALOGUE_SPATIAL_OVERLAP`,
      );
      requireContract(
        spatiallySortedLines.every((line) => Number(line.y) + Number(line.height) <= 540),
        `${sceneId}: KINETIC_DIALOGUE_SAFE_BAND_EXCEEDED`,
      );
    }
    const chronologicallySortedNames = [...names].sort((left, right) => Number(left.start) - Number(right.start));
    requireContract(
      chronologicallySortedNames.every((name, nameIndex) =>
        nameIndex === 0 ||
        Number(chronologicallySortedNames[nameIndex - 1].start) +
          Number(chronologicallySortedNames[nameIndex - 1].duration) +
          Number(chronologicallySortedNames[nameIndex - 1]["fade-out"] ?? 0) <= Number(name.start)
      ),
      `${sceneId}: KINETIC_DIALOGUE_TEMPORAL_OVERLAP`,
    );
    requireContract(lines.every((line) => names.some((name) => String(line.id).startsWith(String(name.id).replace(/_name$/, "_line_")))), `${sceneId}: KINETIC_DIALOGUE_ORPHAN_LINE`);
    requireContract(elements.filter((element) => element.type === "text").length === names.length + lines.length, `${sceneId}: UNAPPROVED_TEXT_LAYER`);
    requireContract(elements.filter((element) => element.type === "image").every((element) => element["z-index"] === 0), `${sceneId}: UNAPPROVED_IMAGE_LAYER`);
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
  requireContract(music.loop === -1 && typeof music.volume === "number" && music.volume >= 0.75 && music.volume <= 0.9, "BACKGROUND_MUSIC_MIX_INVALID");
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
    const renderVolume = FOLEY_RENDER_VOLUME[String(effect.sfx_key)];
    requireContract(typeof renderVolume === "number", `FOLEY_MIX_PROFILE_MISSING:${String(effect.sfx_key)}`);
    requireContract(renderVolume > 0 && renderVolume <= 1.5, "FOLEY_RENDER_VOLUME_INVALID");
    const elements = arrayValue(scene.elements, "MOVIE_SCENE_ELEMENTS_MISSING");
    elements.push({
      id: `${effect.scene_id}_sfx_${effect.event_id}`,
      type: "audio",
      src: source,
      start: effect.start_seconds,
      duration: effect.duration_seconds,
      volume: renderVolume,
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
    const storyId = typeof body.story_id === "string" ? body.story_id : null;
    const soundEffects = body.sound_effects ?? (storyId ? await loadApprovedFoley(storyId) : undefined);
    const foleyCount = appendFoley(scenes, soundEffects);
    const clientData = objectValue(movie["client-data"], "CLIENT_DATA_MISSING");
    clientData.production_contract = CONTRACT;
    clientData.production_contract_version = CONTRACT_VERSION;
    clientData.layer_model = "background_plus_planar_character_motion_plus_kinetic_dialogue";
    clientData.foley_event_count = foleyCount;
    clientData.music_required = true;
    return response(200, { ok: true, contract_version: CONTRACT_VERSION, production_contract: CONTRACT, movie });
  } catch (error) {
    if (error instanceof ContractError) {
      console.error("apply-production-v4 contract rejected", error.code);
      return response(422, { ok: false, error_code: error.code });
    }
    if (error instanceof SyntaxError) return response(400, { ok: false, error_code: "INVALID_JSON" });
    console.error("apply-production-v4 failed", error instanceof Error ? error.name : "UnknownError");
    return response(500, { ok: false, error_code: "INTERNAL_ERROR" });
  }
});

