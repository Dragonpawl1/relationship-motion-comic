import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { TEMPLATE_VERSION } from "../supabase/functions/build-render-payload/builder.ts";

const migration = await readFile(
  new URL("../supabase/migrations/20261009155000_allow_verified_30fps_template_v24.sql", import.meta.url),
  "utf8",
);

assert.equal(TEMPLATE_VERSION, "json2video_moki_luma_v24_verified_30fps");
assert.match(migration, new RegExp(`'${TEMPLATE_VERSION}'`));
assert.match(migration, /claim_render_submission_v1/);
assert.match(migration, /EXPECTED_V23_TEMPLATE_ALLOWLIST_NOT_FOUND/);

console.log("render template allowlist migration tests passed");
