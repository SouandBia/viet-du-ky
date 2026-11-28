---
name: phaser-gameplay
description: Build or debug Phaser 2D scenes, character movement, collision, interaction, Tiled assets and React lifecycle.
---

# Phaser Gameplay

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Keep React UI and Phaser scene responsibilities separate; one scene/game lifecycle with cleanup of listeners, timers and canvas.
2. Use local scene coordinates, stable scene/object IDs, collision layers, input and interaction range.
3. Render original or licensed assets with provenance; offline placeholders are allowed and labeled.
4. Send intents to backend for business actions; visual state must not authorize wallet/stock changes.
5. Ensure movement, NPC interaction and production mini-game are actually playable.

## Verification
Run frontend tests and browser E2E for map-to-scene, movement/collision, interact, save/reload, resizing and unmount/remount without duplicate canvases.
