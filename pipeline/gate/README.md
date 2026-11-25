# Pack 1 (offline part): style lock + script gate

Copy this whole folder to `D:\Roshan\PocketRules\pipeline\gate\`.

Test it in PowerShell (no API key needed):

    cd D:\Roshan\PocketRules
    .\pipeline\.venv\Scripts\python.exe pipeline\gate\script_gate.py pipeline\gate\sample_good.json
    .\pipeline\.venv\Scripts\python.exe pipeline\gate\script_gate.py pipeline\gate\sample_bad.json

Expected: good prints PASS, bad prints FAIL with reasons.

Files
- style.lock.json: locked identity (palette, fonts, voice, captions, poses) and gate thresholds. Change values only with a version bump.
- script_gate.py: checks length, hook, arc timing, loop ending, source, persona and rule lines, label, international wording, readability, and variety vs data/history.json.
- sample_good.json / sample_bad.json: test scripts. The good one is a dramatized example, not for posting.
- data/history.json: starts empty. `--record` appends each passing script.
