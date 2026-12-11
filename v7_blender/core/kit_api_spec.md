# PocketRules Raw-Kit Blender 5.3 API Spec (100% Verified Against Source Code)

## Core Imports (`v7_blender`, `v7_blender/core`, `PIL`, and `scipy` are already on `sys.path`)

* `import sys, bpy, math, json, wave, argparse`

* `from mathutils import Vector`

* `from pathlib import Path`

* `from PIL import Image, ImageDraw, ImageFont`

* `from core.toonrig import Toon, paint_faces`

* `from core import pocket_cast, toonparts, props_lib`

* `from core.render_profile import apply_profile, should_skip_frame`

## 1. Custom Story Costumes (NEVER use generic banker suits unless the story calls for it)

Register bespoke character specs BEFORE creating `Toon`:

```
_CUSTOM_SPECS = {}
_orig_spec_of = pocket_cast.spec_of
def _custom_spec_of(role):
    if isinstance(role, dict): return role
    return _CUSTOM_SPECS.get(role, _orig_spec_of(role))
pocket_cast.spec_of = _custom_spec_of
toonparts.spec_of = _custom_spec_of

_CUSTOM_SPECS["ronald"] = pocket_cast._make_spec(
    prop="man", outfit="work_jacket", hair_style="short_part", hair="#888888",
    shirt="#5a6b52", coat="#6b5842", plaid="#3a4a35", moustache="walrus",
    hat="cap", hat_col="#4a4238", seed=11
)

```

Valid `outfit` values: `"suit"`, `"dress"`, `"casual_shirt"`, `"overalls"`, `"hoodie"`, `"apron_worker"`, `"work_jacket"`, `"cardigan"`.
Exact kwargs on `pocket_cast._make_spec`: `prop` (`"man"|"woman"|"senior"|"kid"`), `outfit`, `hair_style`, `hair`, `hat`, `hat_col`, `glasses` (bool), `shirt`, `coat`, `tie`, `bowtie`, `vest`, `dress_col`, `polka`, `apron_col`, `belt_col`, `plaid`, `suspenders`, `moustache`, `beard` (bool), `seed` (int).

## 2. Character Rig (`Toon`) & Animation (EXACT VERIFIED SOURCE CODE CONTRACT)

* **CRITICAL: `root` is a CALLABLE `lambda f: (x, y, z)` returning the character's world foot position at frame `f`.**

  * `Toon` has NO `.root` attribute! NEVER access `t.root` or pass a Blender object as `root`.

  * Example:

    ```
    t_lead = Toon(
        name="lead", role="ronald", h=1.72, key=key_light, cam=cam_obj, seed=1,
        root=lambda f: (-0.45, 0.0, 0.0),
        parts_dir=str(ep_dir / "parts"),
    )
    
    ```

* `key_light` MUST be a Blender Light object (`bpy.data.objects.new("Key", light_data)`). `cam_obj` MUST be the active Camera object (`scene.camera = cam_obj`).

* **Lip-sync (`dialogue_spans.json` / `words.json`):**

  * `words.json` entries use keys `"s"` (start sec), `"e"` (end sec), `"w"` (word)—NOT `"start"`/`"end"`.

  * Keep narrator off characters' mouths! Pass `dialogue_spans` (from `ep_dir / "audio" / "dialogue_spans.json"` if non-empty, else `[]`):
    `t.speak(spans, 0.0, str(words_json), audio_path=str(vo_wav), fps=24, gain=1.0, nf=total_frames)`

* Keyframing poses (Rick 4-5 frame snap moves + crisp holds):
  `t.key(f, lean=0.0, squash=1.0, hop=0.0, dx=0.0, turn=0.0, tilt=0.0, hdx=0.0, hdy=0.0, hsq=1.0, hat_lift=0.0, hat_tilt=0.0)`

* Before the render loop:

  ```
  for t in toons:
      t.solve(frames_to_render)
  face_map = paint_faces(toons, frames_to_render, faces_dir=str(ep_dir / "faces"))
  
  ```

* **EXACT Per-Frame Render Order (Blender 5.3 Safe — ZERO `action.fcurves`!):**

  * **NEVER access `action.fcurves` or `action.curves`** (removed in Blender 5.3!).

  * Instead, set `cam_obj.location`, `cam_obj.rotation_euler`, `cam_obj.data.lens`, and prop visibility **directly in Python inside the per-frame loop** before `t.pose(f)`!

  ```
  for f in frames_to_render:
      out_png = out_dir / f"frame_{f:04d}.png"
      if not args.preview and should_skip_frame(str(out_png)):
          continue
      scene.frame_set(f)
      set_camera_and_props_for_frame(f, cam_obj)  # pure Python camera cuts & prop visibility!
      bpy.context.view_layer.update()  # MUST run BEFORE t.pose(f) so cam.matrix_world updates!
      for t in toons:
          t.pose(f, face_png=face_map.get((t.name, f)))
      bpy.context.view_layer.update()
      scene.render.filepath = str(out_png)
      bpy.ops.render.render(write_still=True)
  
  ```

## 3. World Building, Procedural Materials & Readable PIL Charts/Signs (CRITICAL)

* Build ALL custom 3D world geometry (ground, walls, gas pumps, counters, desks, shelves, stock boxes) using **standard Blender primitives**:
  `bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, z))` -> `obj = bpy.context.active_object; obj.scale = (w, d, h)`
  `bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z))`
  `bpy.ops.mesh.primitive_plane_add(size=1.0, location=(x, y, z))`

* **Materials — ONLY use 100% procedural `props_lib.solid_mat` (zero external textures):**
  `mat = props_lib.solid_mat(name="wood_desk", color="#7a4a2a", rough=0.72, metal=0.0, emit=None, estr=0.0, coat=0.0, bumpn=0.25, bscale=25.0)`
  Apply via `obj.data.materials.append(mat)`.

* **FORBIDDEN `props_lib` calls (NEVER call these):**
  `M_wood`, `M_canvas`, `M_straw`, `tex_mat`, `iron_mat`, `rope_mat`, `place_asset`, `box`, `tube`, `lathe`, `sweep`, `crate`, `bench`, `stool`, `chest`, `lantern`.

* EVERY sign, whiteboard, newspaper, stock certificate, or comparison chart MUST be painted with PIL (`1024x1024` or `1280x720`), with **real numbers and short bold text from the script** (`font_size >= 48` using `C:/Windows/Fonts/arialbd.ttf` with `ImageFont.load_default()` fallback), saved using an **ABSOLUTE path** (`cards_dir = ep_dir / "_cards"; cards_dir.mkdir(exist_ok=True); img_path = str(cards_dir / "sign.png")`), and mapped via `ShaderNodeTexImage` -> Principled BSDF / Emission onto an upright `primitive_plane_add` facing the camera (`rotation_euler = (math.pi/2, 0, 0)` when camera looks along `+Y`).

* NEVER leave a chart or whiteboard blank. NEVER place a card edge-on to the camera.

## 4. Camera, Framing & Rick Lighting Rules (CRITICAL)

* Call `apply_profile(scene, fmt=args.format, backend=args.backend, quality="preview" if args.preview else "final")`.

* **Lens floor:** ALWAYS use `35mm` to `55mm` lens (`cam_obj.data.lens >= 35.0`). NEVER use `< 30mm` fish-eye distortion.

* **9:16 Shorts Safe Zone:** Keep all actor heads strictly inside horizontal `[12% .. 76%]` (strictly LEFT of the right 16% YouTube Shorts UI rail) and vertical `[18% .. 72%]` (clear of top 12% and bottom 24% captions).

* **16:9 Long-Form:** Cinematic 2-shots, over-the-shoulder, and clean widescreen data inserts.

* **Pacing:** Cut camera angles every `2.5-4.0s` inside `set_camera_and_props_for_frame(f, cam_obj)` synced to `words.json` timestamps; final frame should visually echo Frame 1 for seamless looping on Shorts.

## 5. Required CLI Interface for Generated `build_scene.py`

Parse args AFTER `"--"` (`argv = sys.argv[sys.argv.index("--") + 1:]`):
`blender -b --factory-startup --python-use-system-env --python-exit-code 1 -P build_scene.py -- <episode_dir> --format short|long --backend local_eevee_fast|local_eevee|cloud_cycles [--preview] [--start-frame N] [--end-frame N]`

* ALWAYS resolve `ep_dir = Path(args.episode_dir).resolve()` (absolute path!).

* Compute `total_frames = math.ceil(vo_duration_s * 24)` from `ep_dir / "audio" / "vo_master.wav"` using stdlib `wave`.

* If `--preview`: render 12 evenly spaced keyframes (ALWAYS including frame `1` and `total_frames`) to `ep_dir / "preview_frames" / f"frame_{f:04d}.png"`.

* Else: render `start_frame..end_frame` to `ep_dir / "frames" / f"frame_{f:04d}.png"`.