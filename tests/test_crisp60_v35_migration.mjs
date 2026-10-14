import assert from "node:assert/strict";
import fs from "node:fs";

const migration = fs.readFileSync(
  new URL("../supabase/migrations/20261014213000_stage_crisp60_collisionfree_v35.sql", import.meta.url),
  "utf8",
);

assert.match(migration, /motion:v9:moki-walk/);
assert.match(migration, /motion:v9:luma-wait-wave/);
assert.match(migration, /motion:v9:couple-hug/);
assert.match(migration, /motion\/v9\/%/);
assert.match(migration, /json2video_moki_luma_v33_crisp60_collisionfree_text/);
assert.match(migration, /foley:v9:waiting-foot-taps/);
assert.match(migration, /human_listening_qa":"pending"/);
assert.match(migration, /'validation_pending'/);
assert.doesNotMatch(migration, /foley:v9:waiting-foot-taps','sound_effect','approved'/);

console.log("crisp60 v35 staging migration: PASS");
