import assert from "node:assert/strict";
import fs from "node:fs";

const migration = fs.readFileSync(
  new URL("../supabase/migrations/20261015125410_release_natural60_fixed_scale_v36.sql", import.meta.url),
  "utf8",
);

assert.match(migration, /motion:v10:moki-walk/);
assert.match(migration, /motion:v10:luma-wait-wave/);
assert.match(migration, /motion:v10:couple-hug/);
assert.match(migration, /motion\/v10\/%/);
assert.match(migration, /json2video_moki_luma_v34_natural60_fixed_scale/);
assert.match(migration, /constant_character_height/);
assert.match(migration, /scale_change/);
assert.match(migration, /waiting_foot_tap_soft',0\.00,4\.00/);
assert.match(migration, /hug_fabric_soft',0\.95,1\.15/);
assert.match(migration, /TEMPLATE_ALLOWLIST_V36_ANCHOR_NOT_FOUND/);

console.log("natural60 fixed-scale v36 migration: PASS");
