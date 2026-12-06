import os, re, subprocess, sys
from pathlib import Path

WIDEN = {"CU": "MS", "MS": "FS", "FS": "WS"}

def main():
    vid = sys.argv[1]
    max_tries = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    root = Path(__file__).resolve().parents[3]
    vdir = root / "src" / "videos" / vid
    takes_p, stage_p = vdir / "takes.ts", vdir / "stage.ts"
    env = os.environ.copy()
    env["VIDEO"] = vid
    env["REMOTION_LOOK"] = "lite"

    for attempt in range(1, max_tries + 1):
        p = subprocess.run(["npx", "tsx", "--tsconfig", f"src/videos/{vid}/tsconfig.json", "src/engine/check/gates.ts"], cwd=str(root), env=env,
                           capture_output=True, text=True, shell=True)
        out = p.stdout + "\n" + p.stderr
        if p.returncode == 0 and "hard=0" in out:
            print(f"AUTO-HEAL PASS: hard=0 (attempt {attempt}/{max_tries})")
            sys.exit(0)
        changed = False
        tk = takes_p.read_text(encoding="utf-8") if takes_p.exists() else ""
        st = stage_p.read_text(encoding="utf-8") if stage_p.exists() else ""
        for line in out.splitlines():
            if not line.strip().startswith("FAIL"):
                continue
            m_crop = re.search(r"FAIL\s+(CROP|HEADROOM)\s+([a-zA-Z]+)\d*", line)
            if m_crop and tk:
                shot = m_crop.group(2)
                def widen_fn(m):
                    nonlocal changed; changed = True
                    return m.group(1) + WIDEN.get(m.group(2), "WS") + m.group(3)
                ntk = re.sub(rf"(K\(R\.{shot}[^']*'[a-z0-9_]+',\s*')(CU|MS|FS)(')", widen_fn, tk, count=1)
                if ntk == tk:
                    ntk = re.sub(rf"(K\(R\.{shot}[^\)]*sx:\s*)-?[0-9.]+", r"\g<1>0", tk, count=1)
                    if ntk != tk: changed = True
                tk = ntk
            m_pp = re.search(r"PP\s+(\w+)/(\w+)", line)
            if m_pp and st:
                a2 = m_pp.group(2)
                def nudge_pp(m):
                    nonlocal changed; x = float(m.group(2)); changed = True
                    return f"{m.group(1)}{round(x + (0.55 if x >= 0 else -0.55), 2)}{m.group(3)}"
                st = re.sub(rf"(who:\s*'{a2}'[^}}]*?p:\s*\[)(-?[0-9.]+)(,)", nudge_pp, st, count=1)
            m_sol = re.search(r"FAIL\s+LOGIC\s+\w+.*?\b([a-z][a-z0-9_]+)\b.*?(SOLID|WALL|shelf|counter|desk|wall)", line, re.I)
            if m_sol and st:
                act = m_sol.group(1)
                def pull_in(m):
                    nonlocal changed; x = float(m.group(2)); changed = True
                    return f"{m.group(1)}{round(x * 0.72, 2)}{m.group(3)}"
                st = re.sub(rf"(who:\s*'{act}'[^}}]*?p:\s*\[)(-?[0-9.]+)(,)", pull_in, st, count=1)
        if changed:
            if takes_p.exists(): takes_p.write_text(tk, encoding="utf-8")
            if stage_p.exists(): stage_p.write_text(st, encoding="utf-8")
        else:
            print("AUTO-HEAL STOPPED (unhandled failure):\n" + out)
            sys.exit(1)
    print("AUTO-HEAL EXHAUSTED MAX RETRIES:\n" + out)
    sys.exit(1)

if __name__ == "__main__":
    main()