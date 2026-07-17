import { buildMoviePayload, prepareRenderPayload, RenderContractError, stableUuid } from "./builder.ts";

function assertEquals(actual: unknown, expected: unknown): void {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(`ASSERT_EQUALS_FAILED: ${JSON.stringify(actual)} !== ${JSON.stringify(expected)}`);
  }
}

async function assertRejects(
  action: () => Promise<unknown>,
  errorName: string,
  message: string,
): Promise<void> {
  try {
    await action();
  } catch (error) {
    if (error instanceof Error && error.name === errorName && error.message === message) return;
    throw error;
  }
  throw new Error(`ASSERT_REJECTS_FAILED: ${message}`);
}

const fixture = JSON.parse(await Deno.readTextFile(new URL("../../../examples/render-input-waiting-by-the-door.json", import.meta.url)));

Deno.test("edge builder preserves the canonical WP08 payload", async () => {
  const movie = buildMoviePayload(structuredClone(fixture));
  const scenes = movie.scenes as Array<{ elements: Array<Record<string, unknown>> }>;
  const clientData = movie["client-data"] as Record<string, unknown>;
  assertEquals(movie.width, 1080);
  assertEquals(movie.height, 1920);
  assertEquals(scenes.length, 4);
  assertEquals(scenes[0]?.elements[1]?.type, "html");
  assertEquals(scenes[2]?.elements[1]?.src, fixture.scene_assets[2].alternate_image_url);
  assertEquals(clientData.expected_storage_path, `${fixture.story.story_id}/${fixture.render_job_id}.mp4`);
});

Deno.test("runtime preparation is deterministic and blocks public visibility", async () => {
  const request = {
    story_record_status: "assets_ready",
    story: fixture.story,
    scene_assets: fixture.scene_assets,
    development_visibility: "manual_review_without_publishing"
  };
  const first = await prepareRenderPayload(structuredClone(request));
  const second = await prepareRenderPayload(structuredClone(request));
  assertEquals(first.render_job_id, second.render_job_id);
  assertEquals(first.render_request_hash, second.render_request_hash);
  assertEquals((first.movie as Record<string, unknown>).id, first.render_job_id);
  assertEquals(first.render_operation_request_id, await stableUuid(`render_operation:${first.render_idempotency_key}`));
  await assertRejects(
    () => prepareRenderPayload({ ...request, development_visibility: "public" }),
    RenderContractError.name,
    "PUBLIC_VISIBILITY_FORBIDDEN"
  );
});

Deno.test("runtime preparation accepts nested Supabase join rows only when approved", async () => {
  const rows = fixture.scene_assets.map((asset: Record<string, unknown>) => ({
    asset_id: asset.asset_id,
    role: "primary_scene_image",
    validation_status: "passed",
    is_selected: true,
    scenes: { scene_id: asset.scene_id },
    assets: {
      asset_id: asset.asset_id,
      status: asset.asset_status,
      storage_bucket: asset.storage_bucket,
      public_url: asset.primary_image_url,
      alternate_image_url: asset.alternate_image_url,
      environment_overlay_url: asset.environment_overlay_url
    }
  }));
  const result = await prepareRenderPayload({
    story_record_status: "assets_ready",
    story: fixture.story,
    scene_asset_rows: rows,
    development_visibility: "private"
  });
  assertEquals((result.movie as { scenes: unknown[] }).scenes.length, 4);
  rows[0].is_selected = false;
  await assertRejects(
    () => prepareRenderPayload({ story: fixture.story, scene_asset_rows: rows }),
    RenderContractError.name,
    "SCENE_ASSET_NOT_SELECTED"
  );
});
