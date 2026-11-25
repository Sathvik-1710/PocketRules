import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(r"D:\Roshan\PocketRules")
PIPE = ROOT / "pipeline"
SKILL_HOOKSCORE = pathlib.Path(r"D:\Tools\youtube-agent-skill\skills\yt-script\hookscore.py")
TOPICS_FILE = PIPE / "topics.json"
MIN_VERDICT = 70

def score_hook(hook_text: str) -> dict:
    res = subprocess.run(
        [sys.executable, str(SKILL_HOOKSCORE), "--hook", hook_text],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
    )
    out = (res.stdout or res.stderr or "").strip()
    m_verdict = re.search(r"VERDICT\s+(\d+)\s+(\w+)", out)
    m_formula = re.search(r"formula\s+(.+)", out)
    m_weakest = re.search(r"weakest\s+(.+)", out)
    return {
        "hook": hook_text,
        "score": int(m_verdict.group(1)) if m_verdict else 0,
        "verdict": m_verdict.group(2) if m_verdict else "UNKNOWN",
        "formula": m_formula.group(1).strip() if m_formula else "Unknown",
        "weakest": m_weakest.group(1).strip() if m_weakest else "",
        "raw": out,
    }

def build_candidates(t: dict) -> list[str]:
    cost = t.get("cost", "$47")
    window = t.get("window", "3-hour")
    trigger = t.get("trigger", "countdown timer")
    return [
        f"Why are you still losing {cost} to a {window} {trigger}?",
        f"You lose {cost} to a {window} {trigger}—and it's not why you think.",
        f"What happens to your brain 3 seconds before a {window} {trigger} costs you {cost}?",
        f"If you trust a {window} {trigger}, you're quietly losing {cost}—here's how.",
        f"You're losing {cost} to fake {window} {trigger}s, and almost nobody spots the trick.",
    ]

def main():
    topics = json.loads(TOPICS_FILE.read_text(encoding="utf-8"))
    next_topic = next((t for t in topics if not t.get("used")), None)
    if not next_topic:
        print("No unused topics left in topics.json.")
        return

    results = [score_hook(h) for h in build_candidates(next_topic)]
    results.sort(key=lambda x: x["score"], reverse=True)
    best = results[0]
    passed = best["score"] >= MIN_VERDICT

    draft = {
        "channel": "Pocket Rules",
        "topic_id": next_topic["id"],
        "rule_number": next_topic["rule_number"],
        "title": next_topic["title"],
        "gate_passed": passed,
        "min_verdict": MIN_VERDICT,
        "selected_hook": best["hook"],
        "selected_score": best["score"],
        "selected_verdict": best["verdict"],
        "props": next_topic["props"],
        "outro_line": "Subscribe to Pocket Rules for the next money rule.",
        "scored_candidates": results,
    }

    out_draft = PIPE / "next_script_draft.json"
    out_draft.write_text(json.dumps(draft, indent=2), encoding="utf-8")

    for i, r in enumerate(results, 1):
        print(f"[{i}] {r['score']:>3} ({r['verdict']}) | {r['formula']}")
        print(f"    {r['hook']}")
        if r["weakest"]:
            print(f"    weakest: {r['weakest']}")

    print("\n=== WINNER BREAKDOWN ===")
    print(best["raw"])
    print(f"\nGATE: {'PASS' if passed else 'FAIL'} | Winner ({best['score']}): {best['hook']}")

if __name__ == "__main__":
    main()
