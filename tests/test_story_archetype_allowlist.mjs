import assert from "node:assert/strict";
import fs from "node:fs";

const migration = fs.readFileSync(
  new URL("../supabase/migrations/20261014182000_allow_five_story_archetypes_v32.sql", import.meta.url),
  "utf8",
);

for (const archetype of [
  "waiting_by_the_door",
  "kitchen_homecoming",
  "living_room_reunion",
  "kitchen_to_living_reunion",
  "doorway_to_kitchen_reunion",
]) {
  assert.match(migration, new RegExp(`'${archetype}'`));
}
assert.match(migration, /NORMALIZER_V32_ANCHOR_NOT_FOUND/);
assert.match(migration, /execute v_definition/);

console.log("story archetype allowlist v32: PASS");
