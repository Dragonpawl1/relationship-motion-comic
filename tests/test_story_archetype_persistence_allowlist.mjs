import assert from "node:assert/strict";
import fs from "node:fs";

const migration = fs.readFileSync(
  new URL("../supabase/migrations/20261014185000_allow_five_story_archetypes_persistence_v33.sql", import.meta.url),
  "utf8",
);

for (const archetype of [
  "kitchen_homecoming",
  "living_room_reunion",
  "kitchen_to_living_reunion",
  "doorway_to_kitchen_reunion",
]) {
  assert.match(migration, new RegExp(`when '${archetype}' then`));
}

assert.match(migration, /LIVING_ROOM_REUNION_RULES_FAILED/);
assert.match(migration, /PERSISTENCE_V33_ANCHOR_NOT_FOUND/);
assert.match(migration, /execute v_definition/);

console.log("story archetype persistence allowlist v33: PASS");
