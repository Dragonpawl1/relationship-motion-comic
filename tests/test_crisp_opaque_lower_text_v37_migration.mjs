import assert from "node:assert/strict";
import fs from "node:fs";

const migration = fs.readFileSync(
  new URL("../supabase/migrations/20261015140000_release_crisp_opaque_lower_text_v37.sql", import.meta.url),
  "utf8",
);

assert.match(migration, /motion:v11:moki-walk/);
assert.match(migration, /motion:v11:luma-wait-wave/);
assert.match(migration, /motion:v11:couple-hug/);
assert.match(migration, /motion\/v11\/%/);
assert.match(migration, /json2video_moki_luma_v35_crisp_opaque_lower_text/);
assert.match(migration, /native_delivery_size_px/);
assert.match(migration, /fully_opaque_character_matte/);
assert.match(migration, /TEMPLATE_ALLOWLIST_V37_ANCHOR_NOT_FOUND/);

console.log("crisp opaque lower-text v37 migration: PASS");
