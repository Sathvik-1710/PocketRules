"""Digest any raw source (.txt/.md) in sources/ + weekend data/learnings.json -> director_packet.md"""
import re, sys
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python ingest_source.py <source_file_in_sources_dir>")
    root = Path(__file__).resolve().parents[3]
    repo = root.parents[1]
    src_path = Path(sys.argv[1])
    if not src_path.is_absolute():
        cand = repo / "sources" / src_path
        src_path = cand if cand.exists() else (Path.cwd() / src_path)
    if not src_path.exists():
        raise SystemExit(f"Source file not found: {src_path}")

    raw = src_path.read_text(encoding="utf-8", errors="ignore").strip()
    slug = re.sub(r"[^a-z0-9]+", "_", src_path.stem.lower()).strip("_")
    bible = (root / "src" / "engine" / "prompts" / "director_prompt.md").read_text(encoding="utf-8")
    learn_p = repo / "data" / "learnings.json"
    learnings = learn_p.read_text(encoding="utf-8") if learn_p.exists() else '{"note": "No weekend learnings yet"}'

    out_dir = repo / "sources" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    pkt = out_dir / "director_packet.md"
    pkt.write_text(
        f"# Director Compilation Packet: `{slug}`\n\n"
        f"## Active Taste Bible\n{bible}\n\n"
        f"## Weekend Analytics Learnings (`data/learnings.json`)\n```json\n{learnings}\n```\n\n"
        f"## Raw Source Material (`{src_path.name}`)\n{raw[:12000]}\n",
        encoding="utf-8",
    )
    print(f"DIRECTOR PACKET READY: {pkt}")

if __name__ == "__main__":
    main()