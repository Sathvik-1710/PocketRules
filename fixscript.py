import json, pathlib
d = json.loads(pathlib.Path("script.json.bak").read_text(encoding="utf-8"))
d["voice"] = "af_heart"
d["speed"] = 0.97
pathlib.Path("script.json").write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
print("ok", d["voice"], d["speed"], len(d["lines"]), "lines")
