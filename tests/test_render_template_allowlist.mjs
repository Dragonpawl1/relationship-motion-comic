import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { TEMPLATE_VERSION } from "../supabase/functions/build-render-payload/builder.ts";

const migration = await readFile(
  new URL("../supabase/migrations/20261015125410_release_natural60_fixed_scale_v36.sql", import.meta.url),
  "utf8",
);

assert.equal(TEMPLATE_VERSION, "json2video_moki_luma_v34_natural60_fixed_scale");
assert.match(migration, new RegExp(`'${TEMPLATE_VERSION}'`));
assert.match(migration, /claim_render_submission_v1/);
assert.match(migration, /TEMPLATE_ALLOWLIST_V36_ANCHOR_NOT_FOUND/);

console.log("render template allowlist migration tests passed");
