"""Fast 4-world single-frame proof for Step 3 (outdoor_yard, bespoke_visual_brief, time-of-day & rain FX)."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
V7_ROOT = TESTS_DIR.parent
TOOLS_DIR = V7_ROOT / "tools"
SETS_DIR = V7_ROOT / "sets"
PY_EXE = r"C:\Users\sathv\AppData\Local\Programs\Python\Python314\python.exe"

for p in (str(TOOLS_DIR), str(SETS_DIR), str(V7_ROOT / "core")):
    if p not in sys.path:
        sys.path.insert(0, p)


def _clear_set_cache() -> int:
    cdir = SETS_DIR / "cache"
    n = 0
    if cdir.is_dir():
        for fn in os.listdir(cdir):
            if fn.endswith(".blend"):
                try:
                    os.remove(cdir / fn)
                    n += 1
                except OSError:
                    pass
    return n


def _analyze_frame(png_path: str) -> dict:
    code = (
        "import json, colorsys, numpy as np; from PIL import Image; "
        f"im=Image.open(r'{png_path}').convert('RGB'); a=np.asarray(im, dtype=np.float32)/255.0; "
        "hsv=np.vectorize(lambda r,g,b: colorsys.rgb_to_hsv(r,g,b)[1])(a[::4,::4,0], a[::4,::4,1], a[::4,::4,2]); "
        "lum=(0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])*255.0; "
        "print(json.dumps({'sat_mean_pct': round(float(hsv.mean()*100.0),2), 'lum_p95': round(float(np.percentile(lum,95)),2)}))"
    )
    return json.loads(subprocess.check_output([PY_EXE, "-c", code], text=True).strip())


def _tile_2x2(paths, labels, out_png: str) -> None:
    code = (
        "from PIL import Image, ImageDraw; "
        f"ps={paths!r}; ls={labels!r}; "
        "ims=[Image.open(p).convert('RGB') for p in ps]; "
        "tw,th=540,960; c=Image.new('RGB',(tw*2,th*2),(18,20,24)); d=ImageDraw.Draw(c); "
        "coords=[(0,0),(tw,0),(0,th),(tw,th)]; "
        "[c.paste(im.resize((tw,th), Image.Resampling.LANCZOS), xy) for im,xy in zip(ims,coords)]; "
        "[d.rectangle([x+12,y+12,x+500,y+44], fill=(15,18,24)) or d.text((x+22,y+20), lb, fill=(255,213,79)) for (x,y),lb in zip(coords,ls)]; "
        f"c.save(r'{out_png}')"
    )
    subprocess.run([PY_EXE, "-c", code], check=True)


def main() -> int:
    import build_episode_v7

    removed = _clear_set_cache()
    print(f"[step3] Cleared {removed} cached .blend file(s).", flush=True)

    base_ep_path = V7_ROOT / "episodes" / "_phase7_verify" / "episode.json"
    base_ep = json.loads(base_ep_path.read_text(encoding="utf-8"))

    worlds = [
        {
            "label": "1: outdoor_yard + golden_hour + comics bin + $0.10/WK",
            "set": "outdoor_yard",
            "theme": "home_study",
            "time_of_day": "golden_hour",
            "prop": "comics trash bin",
            "sign": "$0.10/WK",
            "action": "hold_and_show",
            "weather_fx": "none",
        },
        {
            "label": "2: store_counter + grocery + morning_sun + cans + CASH ONLY",
            "set": "store_counter",
            "theme": "grocery",
            "time_of_day": "morning_sun",
            "prop": "canned goods",
            "sign": "CASH ONLY",
            "action": "slam_on_surface",
            "weather_fx": "none",
        },
        {
            "label": "3: street_storefront + rainy_street + rain FX + LOCKSMITH",
            "set": "street_storefront",
            "theme": "hardware_shop",
            "time_of_day": "rainy_street",
            "prop": "padlock key",
            "sign": "LOCKSMITH",
            "action": "point_at",
            "weather_fx": "rain",
        },
        {
            "label": "4: office_desk + moody_night + hardcover book + ZERO DEBT",
            "set": "office_desk",
            "theme": "corporate_office",
            "time_of_day": "moody_night",
            "prop": "hardcover book",
            "sign": "ZERO DEBT",
            "action": "slam_on_surface",
            "weather_fx": "none",
        },
    ]

    tmp_root = Path(tempfile.mkdtemp(prefix="v7_step3_"))
    rendered_pngs = []
    labels = []
    try:
        for idx, w in enumerate(worlds, 1):
            ep = json.loads(json.dumps(base_ep))
            ep["episode_id"] = f"_step3_w{idx}"
            ep["mood"] = w["time_of_day"]
            ep["bespoke_visual_brief"] = {
                "setting_type": w["set"],
                "theme": w["theme"],
                "time_of_day": w["time_of_day"],
                "signature_foreground_prop": w["prop"],
                "custom_sign_text": w["sign"],
            }
            ep["world_dressing"] = {
                w["set"]: {
                    "mood": w["time_of_day"],
                    "theme": w["theme"],
                    "weather_fx": w["weather_fx"],
                    "hero_props": [],
                }
            }
            sh0 = dict(ep["shots"][0])
            sh0["set"] = w["set"]
            sh0["cam_type"] = "ESTABLISH"
            sh0["duration_s"] = 2.0
            sh0["actions"] = [
                {"actor": ep["cast"][0]["id"], "type": w["action"], "target_prop": "signature_prop", "start_pct": 0.1, "end_pct": 0.8}
            ]
            ep["shots"] = [sh0]
            ep["lines"] = [ep["lines"][0]]
            sh0["line_ids"] = [ep["lines"][0]["id"]]

            ep_dir = tmp_root / f"w{idx}"
            ep_dir.mkdir(parents=True, exist_ok=True)
            (ep_dir / "episode.json").write_text(json.dumps(ep, indent=2), encoding="utf-8")
            out_dir = ep_dir / "frames"
            build_episode_v7.compile_and_render(argparse.Namespace(
                episode_dir=str(ep_dir), format="short", backend="local_eevee_fast",
                preview=False, max_frames=None, out_dir=str(out_dir), frames="12",
            ))
            rep = json.loads((ep_dir / "_build_report.json").read_text(encoding="utf-8"))
            cr_raw = rep.get("clip_reports") or {}
            total_int = sum(int(cr.get("intersections", 0)) for cr in (cr_raw.values() if isinstance(cr_raw, dict) else cr_raw))
            assert total_int == 0, f"World {idx} intersections={total_int}"

            f_png = str(out_dir / "frame_0012.png")
            met = _analyze_frame(f_png)
            print(f"[PASS] World {idx} ({w['set']} / {w['time_of_day']}): intersections=0 | {met}", flush=True)
            assert met["sat_mean_pct"] >= 42.0, f"World {idx} sat_mean_pct={met['sat_mean_pct']} < 42%"
            rendered_pngs.append(f_png)
            labels.append(w["label"])

        proof_png = str(TESTS_DIR / "step3_bespoke_proof.png")
        _tile_2x2(rendered_pngs, labels, proof_png)
        print(f"[PASS] 4-world bespoke proof -> {proof_png}", flush=True)
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
