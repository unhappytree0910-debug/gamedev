---
name: to-prd
description: Turn an agreed conversation or plan into a local product requirements document. Use on explicit request to capture the first playable scope, player goals and acceptance criteria.
---

Synthesize the conversation and the current project into a PRD. Read relevant project guidance, existing requirements and decision records. Identify unanswered questions under Open Decisions and record any assumptions.

## Process

1. Determine the target project and use its existing vocabulary. Capture behavior from the player's or product user's perspective.
2. Specify the first playable release or milestone. Describe the experience from entry through completion or failure, plus the retry or re-entry path when relevant. Record agreed platforms, input and accessibility requirements.
3. Identify where the behavior can be tested from an existing boundary. For applicable Godot work, refer to the project's existing scene, input, art, visual or packaging checks.
4. Save in the user-specified location or the project's existing PRD location. Otherwise use `docs/prd/<topic>.md` in the project. Keep an existing PRD's content unless asked to revise it. Share the file path and call out any decision required before implementing.
5. Treat issue creation or publication as a separate action that requires an explicit request and a target.

## PRD sections

- Problem and intended player or user
- Solution and first playable scope
- User stories and observable acceptance criteria
- Agreed implementation decisions
- Verification and release targets
- Out of scope
- Open decisions and assumptions
