---
name: career-quest
description: Implement career progression, local vocational quests, recipe unlock and achievements in Việt Du Ký.
---

# Career Quest

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read spec II.5–6 and XV.3. Use versioned quest definitions and server-validated completion rules.
2. Start with Hải Ninh khoai gieo, label content provisional until verified with artisans.
3. Track prerequisites, step order, XP, unlock state, rewards and repeatability; make reward claims idempotent.
4. Separate learning progression from purchases; money cannot skip required learning.

## Verification
Test out-of-order events, duplicate reward, locked recipe, replay, persistence and localization. Verify the full learn-to-unlock path.
