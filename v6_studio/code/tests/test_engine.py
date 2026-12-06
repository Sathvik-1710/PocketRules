import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "engine" / "tools"))
from script_gate import validate_script

def test_required_modules_exist():
    req = [
        "pipeline.ps1",
        "src/engine/look/materials.ts",
        "src/engine/core/setBuilder.tsx",
        "src/engine/props/ActionProps.tsx",
        "src/engine/prompts/director_prompt.md",
        "src/engine/tools/ingest_source.py",
        "src/engine/tools/audio_engine.py",
        "src/engine/tools/script_gate.py",
        "src/engine/tools/auto_heal.py",
        "src/engine/tools/build_voice.py",
    ]
    for r in req:
        assert (ROOT / r).exists(), f"Missing engine module: {r}"

def test_no_hardcoded_user_paths_in_code():
    for r in ["pipeline.ps1", "src/engine/look/materials.ts", "src/engine/core/setBuilder.tsx",
              "src/engine/props/ActionProps.tsx", "src/engine/tools/ingest_source.py",
              "src/engine/tools/script_gate.py", "src/engine/tools/auto_heal.py"]:
        txt = (ROOT / r).read_text(encoding="utf-8")
        assert "D:\\Roshan" not in txt and "C:\\Users" not in txt, f"Hardcoded path in {r}"

def test_materials_is_node_safe_for_gates():
    txt = (ROOT / "src/engine/look/materials.ts").read_text(encoding="utf-8")
    assert "typeof document === 'undefined'" in txt, "materials.ts must guard document for Node/gates.ts"
    for kind in ["brick", "wood", "marble", "brass", "velvet", "stone", "plaster", "slate"]:
        assert f"'{kind}'" in txt, f"Missing procedural material: {kind}"

def test_setbuilder_wires_materials():
    txt = (ROOT / "src/engine/core/setBuilder.tsx").read_text(encoding="utf-8")
    assert "getMaterial(" in txt and "toSolids(" in txt

def test_script_gate_rejects_passive_hook():
    bad = "[hook] In 1937, a man built a cart.\n" + "\n".join(f"[b{i}] " + "word " * 22 for i in range(9))
    errs, _, _ = validate_script(bad)
    assert any("passive/history" in e for e in errs), f"Expected passive hook fail, got {errs}"

def test_script_gate_accepts_segment_zero_arc():
    good = "\n".join([
        "[hook] He poured a ton of sand into a brand new locomotive and piped it to his wheels.",
        "[b2] Engineers here are paid by the ton, so that sand is dead weight he hauls for free every single mile.",
        "[b3] The top engineer leans out laughing and shouts is that a locomotive or a cat litter box.",
        "[b4] All summer the big engine carries only coal and beats him over the mountain pass every single morning.",
        "[b5] Then one gray autumn day both crews pull forty heavy cars over three steep hills in a row.",
        "[b6] On the first dry hill the giant engine storms ahead and leaves the sand train choking in dust.",
        "[b7] On the second hill drizzle hits the tracks and his iron wheels spit sparks while he keeps grinning.",
        "[b8] On the third hill wet leaves coat the steel like socks on a kitchen floor and his train stalls completely.",
        "[b9] Behind him the quiet man pulls one brass lever, sand hits the rail, and his forty cars climb straight past.",
        "[b10] The top engineer slides backward yelling throw me some sand, and he smiles sorry the sand is for the cat.",
    ])
    errs, nb, nw = validate_script(good)
    assert not errs, f"Expected valid micro-movie script to pass, got {errs}"
    assert nb == 10 and 150 <= nw <= 230

if __name__ == "__main__":
    test_required_modules_exist()
    test_no_hardcoded_user_paths_in_code()
    test_materials_is_node_safe_for_gates()
    test_setbuilder_wires_materials()
    test_script_gate_rejects_passive_hook()
    test_script_gate_accepts_segment_zero_arc()
    print("ALL ENGINE TESTS PASSED (6/6)")