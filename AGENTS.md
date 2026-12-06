# Pocket Rules — Universal Agent Instructions (`AGENTS.md`)

This repository is engine- and tool-agnostic. Whether working from **Antigravity**, **Claude Code**, **Codex**, **Cursor**, or a terminal:

1. **Read First (in order):**
   - [CLAUDE.md](CLAUDE.md) — Locked `v6_studio/code/` rules, allowed `LOOKS` IDs, YPP compliance, and safety guardrails.
   - [ENGINE_DNA.md](ENGINE_DNA.md) — Empirical 19-reel standards across all 8 pillars (World-Building, Lighting/Feel, Acting, Narration, VO Pauses, Captions, Camera, BGM/SFX).
   - [SESSION_HANDOFF.md](SESSION_HANDOFF.md) — Latest live channel state, open tasks, and analytics status.
   - [.agents/skills/pocketrules-director/SKILL.md](.agents/skills/pocketrules-director/SKILL.md) — Shot-by-shot directing standard.
2. **Never Use Archived Folders:** Ignore `src/core/`, `style3d/`, and `tall_tale_episodes/`. Only build in `D:\Roshan\PocketRules\v6_studio\code\src\videos\<episode_id>\`.
3. **Never Skip Audio or Gates:** Always run `script_gate.py` -> `audio_engine.py` -> `run_v6.ps1 -Mode gates` -> `-Mode sheet` (inspect contact sheet + `loop_seam`) -> `-Mode preview` -> `-Mode full -Look lite`.
4. **Source Secrets Locally (Never Commit/Print):** All API/OAuth tokens live in git-ignored `.secrets/` and Python virtual environment lives in `pipeline\.venv\Scripts\python.exe`.
