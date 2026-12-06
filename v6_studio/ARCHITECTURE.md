# Universal Story-to-3D-Micro-Movie Engine (`v6_studio`)

## 5-Stage Deterministic Pipeline
0. **Source & Script Gate (`src/engine/tools/script_gate.py`):** Enforces mid-action hook (`<=16` words), `115-160` words (`46-58s`), `>=9` beats, zero lecturing.
1. **Broadcast Audio (`src/engine/tools/audio_engine.py`):** Pluggable voice (`edge` / `elevenlabs`), `<=150ms` inter-word silence cap, `-15.0 LUFS`, CC0 music at `-18 dB` + `foley_clean` SFX.
2. **Bespoke 3D World + Auto-Heal (`src/engine/core/setBuilder.tsx`, `src/engine/props/ActionProps.tsx`, `src/engine/tools/auto_heal.py`):** Single `SolidDef[]` renders the story-specific toon 3D set AND generates exact `gates.ts` collision boxes; `auto_heal.py` retries up to 6x until `hard=0`.
3. **15s GPU Contact Sheet (`run_v6.ps1 -Mode sheet`):** 10-panel `5x2` visual critic sheet before full render.
4. **6-Min GPU 1080p Render (`run_v6.ps1 -Mode full`):** Auto-versioned `_v1/_v2` H.264 (`--gl=angle --concurrency=4`, `-Look lite`).

## Automated Tests
Run `python tests/test_engine.py` from `v6_studio/code/`.