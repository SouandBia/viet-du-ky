---
name: world-gis
description: Build or debug GIS layers, map import, protected areas and map-to-scene mapping in Việt Du Ký.
---

# World Gis

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read PROJECT_SPEC.md sections II, VII, XI; identify data source, license, administrative version and CRS.
2. Keep geographic, protected, game-property and verified-business layers separate.
3. Use PostGIS spatial indexes and explicit SRID; reject invalid geometry and check overlaps with protected areas.
4. Use lng/lat in MapLibre; use local x/y in Phaser. Join by stable IDs, not coordinate equality.
5. Use labeled offline fixtures; real imports require provenance, map sovereignty review and permission. Unknown land is pending review, not rentable.

## Verification
Test protected overlap, invalid geometry, coordinate order, boundary cases, duplicate import, layer independence and map-to-scene round trip. Never label demo data as surveyed land.
