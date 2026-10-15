import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { TEMPLATE_VERSION } from "../supabase/functions/build-render-payload/builder.ts";

const migration = await readFile(
  new URL("../supabase/migrations/20261015140000_release_crisp_opaque_lower_text_v37.sql", import.meta.url),
  "utf8",
);

assert.equal(TEMPLATE_VERSION, "json2video_moki_luma_v35_crisp_opaque_lower_text");
assert.match(migration, new RegExp(`'${TEMPLATE_VERSION}'`));
assert.match(migration, /claim_render_submission_v1/);
assert.match(migration, /TEMPLATE_ALLOWLIST_V37_ANCHOR_NOT_FOUND/);

console.log("render template allowlist migration tests passed");
