import assert from "node:assert/strict";
import fs from "node:fs";

const migration = fs.readFileSync(
  new URL("../supabase/migrations/20261014190000_accept_motion_v8_in_production_gate_v34.sql", import.meta.url),
  "utf8",
);

assert.match(migration, /motion\/v8\/%/);
assert.match(migration, /PRODUCTION_GATE_V34_ANCHOR_NOT_FOUND/);
assert.match(migration, /build_production_gate_inputs_v3/);
assert.match(migration, /execute v_definition/);

console.log("production gate motion v8: PASS");
