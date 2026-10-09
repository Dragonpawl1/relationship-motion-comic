import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { TEMPLATE_VERSION } from "../supabase/functions/build-render-payload/builder.ts";

const migration = await readFile(
  new URL("../supabase/migrations/20261009_allow_motion_fix_template_v22.sql", import.meta.url),
  "utf8",
);

assert.equal(TEMPLATE_VERSION, "json2video_moki_luma_v22_motion_fix");
assert.match(migration, new RegExp(`'${TEMPLATE_VERSION}'`));
assert.match(migration, /TEMPLATE_VERSION_INVALID/);
assert.match(migration, /to service_role;/);
assert.doesNotMatch(migration, /to (?:public|anon|authenticated);/);

console.log("render template allowlist migration tests passed");
