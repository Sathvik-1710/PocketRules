import json, pathlib, subprocess, sys

draft_path = pathlib.Path("next_script_draft.json")
hookscore_path = pathlib.Path(r"D:\Tools\youtube-agent-skill\skills\yt-script\hookscore.py")

draft = json.loads(draft_path.read_text(encoding="utf-8"))
for i, item in enumerate(draft["scored_candidates"], 1):
    print(f"--- CANDIDATE {i} ---")
    res = subprocess.run(
        [sys.executable, str(hookscore_path), "--hook", item["hook"]],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
    )
    print((res.stdout or res.stderr).strip())
