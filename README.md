# Pocket Rules

Animated 3D storytelling & behavioral-economics YouTube Shorts / Reels studio (`1080x1920`, `30fps`) built on **Remotion v4**, **Three.js / React Three Fiber**, **FFmpeg**, and a **Python Psychology & QA Pipeline**.

---

## Architecture Overview

```text
PocketRules/
├── AGENTS.md                        # Universal agent instructions & read-order
├── CLAUDE.md                        # Locked v6_studio SOP, YPP guardrails & LOOKS cast
├── ENGINE_DNA.md                    # Empirical 19-reel standards across 8 pillars
├── v6_studio/code/                  # Active 3D + 2D hybrid Remotion production engine
│   ├── run_v6.ps1                   # Canonical runner (gates -> sheet -> preview -> full)
│   └── src/
│       ├── engine/
│       │   ├── chars/               # -Look lite rig, face cel-shading/rim, blink expression transitions
│       │   ├── kits/wonder/         # ModernCars/Truck, HeroProps (WonderCart), DriftingCloudShadows
│       │   ├── look/                # Procedural Canvas textures, lighting rigs, toon shading
│       │   ├── check/               # gates.ts (collision, cropping, foreground occlusion)
│       │   └── tools/
│       │       ├── script_gate.py       # Story-first + YPP + Stage 0-3 psychology validation
│       │       ├── psychology_gate.py   # Illusion of Novelty, open loop <=28s & bespoke prop uniqueness
│       │       ├── build_voice.py       # Clause-by-clause expressive Edge-TTS + studio broadcast EQ
│       │       ├── audio_engine.py      # BGM mixing, twist ducking & SFX alignment -> bed.wav
│       │       ├── timeline.py          # Beat- & sentence-clamped captions -> timeline.ts
│       │       ├── preflight.py         # Pre-render cadence, lively-world & audio alignment checks
│       │       └── audit_psychology.py  # Stage 4 post-render 1s motion, peak & duck verification
│       └── videos/
│           ├── _template/           # Copy to start a new episode
│           └── 09_late_filing_trap/ # Illusion of Novelty + Wonder World showcase episode
├── tools/
│   ├── make_publish_packet.py       # Generates publish JSON, SEO payload & frame0 cover
│   ├── youtube_upload.py            # Private YouTube Data API v3 resumable uploader
│   ├── meta_upload.py               # Lossless FB Reels scheduler & IG Reels queue/uploader
│   ├── mark_published.py            # Updates data/published.json
│   └── learning_log.py              # Stage 6 48h analytics tracker & own-median decision log
└── pipeline/analytics/              # YouTube/Meta analytics collection & weekly loop
```

---

## Quick Download & Setup Guide

### 1. Prerequisites
- **Git** (`git --version`)
- **Node.js LTS** (`>= 20.x`, includes `npm` / `npx`)
- **Python 3.12+** (tested on `3.14`)
- **FFmpeg & FFprobe** on system `PATH` (`ffmpeg -version`)
- *(Windows)* **PowerShell 5.1+**

### 2. Clone the Repository
```powershell
git clone https://github.com/Sathvik-1710/PocketRules.git
cd PocketRules
```

### 3. Install Node Dependencies (`v6_studio/code`)
```powershell
cd v6_studio\code
npm install
cd ..\..
```

### 4. Set Up Python Virtual Environment (`pipeline/.venv`)
```powershell
python -m venv pipeline\.venv
.\pipeline\.venv\Scripts\Activate.ps1
pip install -r v6_studio\requirements.txt
pip install requests numpy pillow opencv-python scikit-image scipy faster-whisper rapidocr-onnxruntime
```
*(Mac/Linux equivalent: `source pipeline/.venv/bin/activate`)*

### 5. Local Secrets Setup (Optional — Only for Live Uploads & Analytics)
All credentials live in a git-ignored `.secrets/` directory at repo root (never commit secrets):
- `.secrets/client_secret.json` — Google OAuth desktop client JSON for YouTube Data API / Analytics
- `.secrets/yt_upload_token.json` — Generated on first `tools/youtube_upload.py` OAuth flow
- `.secrets/meta_token.txt`, `.secrets/ig_user_id.txt` — Instagram Graph API credentials
- `.secrets/meta_page_token.txt`, `.secrets/fb_page_id.txt` — Facebook Page Reels credentials

---

## Episode Production & Verification Workflow

Always execute stages in order from `v6_studio/code`:

1. **Create an episode folder:** copy `src/videos/_template/` to `src/videos/<episode_id>/` and author `psychology.json`, `episode_meta.json`, `script.txt`, `look.ts`, `solids.ts`, `stage.ts`, `takes.ts`, `set.tsx`, and `sfx_map.json`.
2. **Validate Psychology & Story Gates (Stage 0–3):**
   ```powershell
   ..\..\pipeline\.venv\Scripts\python.exe src\engine\tools\script_gate.py <episode_id>
   ```
   *(Enforces premise score >= 13/16, Illusion of Novelty, `<=16w` stake/contrast hook, `but/therefore/so` escalation, open loop closure `<=28s`, bespoke `signature_props` uniqueness, and YPP anti-repetition rules.)*
3. **Generate Expressive Narration, Timeline & BGM/SFX Bed:**
   ```powershell
   ..\..\pipeline\.venv\Scripts\python.exe src\engine\tools\audio_engine.py <episode_id>
   ```
4. **Run Geometry, Occlusion & Preflight Gates:**
   ```powershell
   .\run_v6.ps1 -Video <episode_id> -Mode gates -Look lite
   ```
5. **Render Fast Contact Sheet & Loop Seam (Inspect Before Full Render):**
   ```powershell
   .\run_v6.ps1 -Video <episode_id> -Mode sheet -Look lite
   ```
6. **Render Preview & Full 1080p MP4:**
   ```powershell
   .\run_v6.ps1 -Video <episode_id> -Mode preview -Look lite
   .\run_v6.ps1 -Video <episode_id> -Mode full -Look lite
   ```
7. **Post-Render Psychology Audit (Stage 4):**
   ```powershell
   ..\..\pipeline\.venv\Scripts\python.exe src\engine\tools\audit_psychology.py <episode_id> --mp4 ..\..\renders\<episode_id>.mp4
   ```
8. **Publish & 48h Learning Loop:**
   ```powershell
   cd ..\..
   .\pipeline\.venv\Scripts\python.exe tools\make_publish_packet.py renders\<episode_id>.mp4 --script v6_studio\code\src\videos\<episode_id>\publish_source.json
   .\pipeline\.venv\Scripts\python.exe tools\youtube_upload.py --episode <episode_id> --dry-run
   .\pipeline\.venv\Scripts\python.exe tools\learning_log.py --sync
   ```
