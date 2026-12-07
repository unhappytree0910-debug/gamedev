---
name: handoff
description: Compact an active work session into a local handoff document another Codex session can resume. Use when explicitly asked for a session handoff.
---

Write a concise handoff that a fresh agent can pick up. Use the user's requested destination or the project's existing handoff directory. Otherwise use `docs/handoffs/<date>-<topic>.md` in the project. When there is no project, place it in the current workspace.

- Begin with the timestamp and time zone. Record the project folder, branch or revision when applicable, and the goal for the next session. Ask the next agent to recheck state that can change.
- Capture decisions, current state, verified commands and results, unfinished work, blockers and the smallest concrete next action. Distinguish observations from assumptions.
- Link to existing specs, issue records, captures, commits or diffs. Include a brief Suggested Skills section for skills relevant to the remaining task.
- Exclude credentials, secrets and sensitive personal data. Respect the user's requested scope for any destination beyond the local workspace.
- Use any arguments to tailor the handoff to the next session's focus. Tell the user the handoff file path.
