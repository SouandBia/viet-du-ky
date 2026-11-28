---
name: ai-scene-generation
description: Implement image-to-editable-scene pipeline, asset resolution, layout validation and moderation in Việt Du Ký.
---

# Ai Scene Generation

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read spec VIII. Validate consent, upload limits, MIME/decode, EXIF removal and private object storage.
2. Use mock vision first; structured schema with object IDs, asset IDs, local coordinates, dimensions, rotation, collision and interactions.
3. Resolve only approved assets; validate schema, bounds, entrance/reachability, overlaps and quotas.
4. Allow edits; revalidate on publish and require moderation. No eval or arbitrary URL fetch; real providers opt-in.
5. Record model/provider and scene schema version, delete/retention and cost caps.

## Verification
Test malformed model JSON, unknown asset, impossible path, oversized upload, unauthorized edit/publish, provider failure and offline fixture. See references/scene-contract.md.
