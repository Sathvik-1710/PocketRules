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

## write_script.py (needs the API key for real runs)
Copy `write_script.py` and `data\sources.json` too.

Free test (no key, no cost, uses a mock):

    .\pipeline\.venv\Scripts\python.exe pipeline\gate\write_script.py --dry-run

Real run (after the key works and `pip install anthropic`):

    .\pipeline\.venv\Scripts\python.exe pipeline\gate\write_script.py

Safety: max 3 tries, hard cap $0.40 per run, nothing queued unless the gate and fact-check pass.
The real API path has not been tested yet.
