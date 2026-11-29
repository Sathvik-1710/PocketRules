#!/usr/bin/env python3
"""
Pocket Rules – T11 Analytics: Meta (Instagram + Facebook) Collector (`pipeline/analytics/collect_meta.py`)
=========================================================================================================
Read-only collector for Instagram Reels & Facebook Page video/Reel insights.

Modes:
  --mock      (default) Use fixture data into data/mock/, never touch live data/ files.
  --dry-run   Print planned API URLs (token redacted), send nothing.
  --live      Real Graph API calls using graph_api_version from config/metrics.json.

Tokens (never printed, committed, or logged):
  - META_ACCESS_TOKEN or .secrets/meta_token.txt (Instagram / User / Page token)
  - META_PAGE_ACCESS_TOKEN or .secrets/meta_page_token.txt (optional Page token for FB Page video_insights)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from common import (
    DEFAULT_ANALYTICS_JSONL,
    DEFAULT_ANALYTICS_LATEST,
    DEFAULT_CONFIG_PATH,
    DEFAULT_FIXTURE_DIR,
    DEFAULT_LOG_DIR,
    DEFAULT_PUBLISHED_PATH,
    MOCK_ANALYTICS_JSONL,
    MOCK_ANALYTICS_LATEST,
    MOCK_PUBLISHED_PATH,
    ROOT,
    http_get_json,
    is_too_new,
    load_config,
    load_published,
    log_msg,
    make_metric_row,
    make_null_row,
    parse_api_error,
    save_jsonl_and_latest,
)

SECRETS_DIR = ROOT / ".secrets"


def _load_secret(env_var: str, filename: str) -> str | None:
    val = os.environ.get(env_var, "").strip()
    if val:
        return val
    p = SECRETS_DIR / filename
    if p.exists():
        txt = p.read_text(encoding="utf-8").strip()
        if txt:
            return txt
    return None


def check_meta_connection(config_path: Path = DEFAULT_CONFIG_PATH, published_path: Path = DEFAULT_PUBLISHED_PATH) -> dict[str, Any]:
    """Check Meta (Instagram + Facebook) analytics readiness without exposing secrets."""
    cfg = load_config(config_path)
    pub = load_published(published_path)
    ig_tok = bool(_load_secret("META_ACCESS_TOKEN", "meta_token.txt"))
    ig_uid = bool(_load_secret("IG_USER_ID", "ig_user_id.txt"))
    fb_tok = bool(_load_secret("META_PAGE_ACCESS_TOKEN", "meta_page_token.txt") or ig_tok)
    ig_ids = sum(1 for ep in pub.values() if str(ep.get("instagram_media_id") or "").isdigit())
    ig_shortcodes = sum(1 for ep in pub.values() if ep.get("instagram_shortcode") and not str(ep.get("instagram_media_id") or "").isdigit())
    fb_ids = sum(1 for ep in pub.values() if (ep.get("facebook_video_id") or "").strip())
    return {
        "graph_api_version": (cfg.get("meta") or {}).get("graph_api_version"),
        "instagram_enabled": bool((cfg.get("instagram") or {}).get("enabled", True)),
        "facebook_enabled": bool((cfg.get("facebook") or {}).get("enabled", False)),
        "meta_token_present": ig_tok,
        "ig_user_id_present": ig_uid,
        "fb_token_present": fb_tok,
        "episodes_with_ig_id": ig_ids,
        "episodes_pending_shortcode_resolve": ig_shortcodes,
        "episodes_with_fb_id": fb_ids,
    }


def _resolve_ig_shortcodes(
    published_path: Path,
    published: dict[str, dict[str, Any]],
    graph_version: str,
    token: str,
    log_dir: Path,
) -> dict[str, dict[str, Any]]:
    """Auto-resolve Instagram Reel shortcodes in published.json to numeric IG Media IDs when IG_USER_ID exists."""
    ig_uid = _load_secret("IG_USER_ID", "ig_user_id.txt")
    pending = [
        (ep_id, ep.get("instagram_shortcode"))
        for ep_id, ep in published.items()
        if ep.get("instagram_shortcode") and not str(ep.get("instagram_media_id") or "").isdigit()
    ]
    if not ig_uid or not pending:
        return published

    url = f"https://graph.facebook.com/{graph_version}/{ig_uid}/media?fields=id,shortcode,permalink&limit=50&access_token={token}"
    data, err = http_get_json(url, platform="instagram")
    if not data or not isinstance(data.get("data"), list):
        log_msg(f"[instagram] Could not resolve {len(pending)} IG shortcode(s): {err or 'empty_media_list'}", level="WARN", log_dir=log_dir)
        return published

    sc_map = {str(item.get("shortcode")): str(item.get("id")) for item in data["data"] if item.get("shortcode") and str(item.get("id") or "").isdigit()}
    updated = 0
    raw_full = json.loads(published_path.read_text(encoding="utf-8")) if published_path.exists() else {}
    for ep_id, sc in pending:
        mid = sc_map.get(str(sc))
        if mid:
            published[ep_id]["instagram_media_id"] = mid
            if isinstance(raw_full.get(ep_id), dict):
                raw_full[ep_id]["instagram_media_id"] = mid
            updated += 1
    if updated and raw_full:
        published_path.with_suffix(".json.bak").write_bytes(published_path.read_bytes())
        published_path.write_text(json.dumps(raw_full, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        log_msg(f"[instagram] Auto-resolved {updated} IG Reel shortcode(s) -> numeric instagram_media_id.", log_dir=log_dir)
    return published


def _get_graph_api_version(cfg: dict[str, Any], log_dir: Path = DEFAULT_LOG_DIR) -> str:
    ver = ((cfg.get("meta") or {}).get("graph_api_version") or "").strip()
    if not ver or ver.lower() == "not found":
        log_msg("FATAL CONFIG ERROR: meta.graph_api_version missing or 'not found' in config/metrics.json", level="ERROR", log_dir=log_dir)
        sys.exit(2)
    return ver


def _parse_graph_insights(data: dict[str, Any], platform: str, log_dir: Path = DEFAULT_LOG_DIR) -> tuple[dict[str, Any] | None, str | None]:
    if "error" in data:
        return None, parse_api_error(data["error"].get("code"), data, platform=platform, log_dir=log_dir)
    items = data.get("data", [])
    metrics: dict[str, Any] = {}
    for item in items:
        name = item.get("name")
        vals = item.get("values") or []
        if name and vals and vals[0].get("value") is not None:
            metrics[name] = vals[0]["value"]
    if not metrics:
        return None, "empty_data"
    return metrics, None


def _collect_meta_platform(
    platform: str,
    plat_cfg: dict[str, Any],
    graph_version: str,
    id_field: str,
    metric_key: str,
    endpoint_suffix: str,
    fixture_name: str,
    token_env: str,
    token_file: str,
    mode: str,
    published: dict[str, dict[str, Any]],
    fixture_dir: Path,
    log_dir: Path,
    fixture_override: str | None = None,
    pull_date: str | None = None,
) -> list[dict[str, Any]]:
    """Shared Meta platform collection loop (Instagram or Facebook)."""
    if not plat_cfg.get("enabled", True):
        log_msg(f"[{platform}] disabled by default in config/metrics.json (docs not verified — awaiting Rosh excerpts); skipping.", level="WARN", log_dir=log_dir)
        return []

    metric_list: list[str] = plat_cfg[metric_key]
    is_mock = (mode == "mock")
    token: str | None = None
    if mode == "live":
        token = _load_secret(token_env, token_file)
        if not token and platform == "facebook":
            token = _load_secret("META_ACCESS_TOKEN", "meta_token.txt")
        if not token:
            log_msg(f"[{platform}] {token_env} not set and .secrets/{token_file} missing; skipping {platform}.", level="WARN", log_dir=log_dir)
            return [
                make_null_row(ep_id, platform, "missing_token", pull_date=pull_date)
                for ep_id, ep in published.items() if ep.get(id_field)
            ]

    rows: list[dict[str, Any]] = []
    metric_str = ",".join(metric_list)

    for ep_id, ep in published.items():
        obj_id = (ep.get(id_field) or "").strip()
        if not obj_id:
            log_msg(f"[{platform}] {ep_id}: no {id_field}, skipping.", log_dir=log_dir)
            continue

        if is_too_new(ep.get("posted_at_utc")):
            log_msg(f"[{platform}] {ep_id}: younger than 48h -> marked 'too_new', excluded from comparisons.", log_dir=log_dir)
            if mode != "dry-run":
                rows.append(make_null_row(ep_id, platform, "too_new", pull_date=pull_date, is_mock=is_mock))
            continue

        base_url = f"https://graph.facebook.com/{graph_version}/{obj_id}/{endpoint_suffix}?metric={metric_str}"
        if mode == "dry-run":
            log_msg(f"[{platform}] {ep_id} [DRY-RUN] GET {base_url}&access_token=REDACTED", log_dir=log_dir)
            continue

        if mode == "mock":
            fname = fixture_override or fixture_name
            data = json.loads((fixture_dir / fname).read_text(encoding="utf-8"))
        else:
            data, err_reason = http_get_json(f"{base_url}&access_token={token}", platform=platform)
            if data is None:
                rows.append(make_null_row(ep_id, platform, err_reason or "api_error", pull_date=pull_date, is_mock=False))
                continue

        metrics, parse_err = _parse_graph_insights(data, platform=platform, log_dir=log_dir)
        if parse_err:
            log_msg(f"[{platform}] {ep_id}: null metrics ({parse_err})", level="WARN", log_dir=log_dir)
            rows.append(make_null_row(ep_id, platform, parse_err, pull_date=pull_date, is_mock=is_mock))
            continue

        rows.append(make_metric_row(ep_id, platform, metrics, pull_date=pull_date, is_mock=is_mock))
        log_msg(f"[{platform}] {ep_id}: OK ({', '.join(f'{k}={v}' for k, v in list(metrics.items())[:3])})", log_dir=log_dir)

    return rows


def collect_meta(
    mode: str = "mock",
    published_path: Path | None = None,
    config_path: Path = DEFAULT_CONFIG_PATH,
    jsonl_path: Path | None = None,
    latest_path: Path | None = None,
    fixture_dir: Path = DEFAULT_FIXTURE_DIR,
    log_dir: Path = DEFAULT_LOG_DIR,
    ig_fixture_override: str | None = None,
    fb_fixture_override: str | None = None,
    pull_date: str | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Collect Instagram and Facebook metrics independently; one failing never blocks the other."""
    cfg = load_config(config_path)
    graph_version = _get_graph_api_version(cfg, log_dir=log_dir)

    # Mock isolation: --mock writes to data/mock/ & reads published_mock.json
    if mode == "mock":
        published_path = published_path or MOCK_PUBLISHED_PATH
        jsonl_path = jsonl_path or MOCK_ANALYTICS_JSONL
        latest_path = latest_path or MOCK_ANALYTICS_LATEST
    else:
        published_path = published_path or DEFAULT_PUBLISHED_PATH
        jsonl_path = jsonl_path or DEFAULT_ANALYTICS_JSONL
        latest_path = latest_path or DEFAULT_ANALYTICS_LATEST

    published = load_published(published_path)
    if not published:
        log_msg("[meta] No published episodes to collect.", log_dir=log_dir)
        return [], []

    if mode == "live":
        live_tok = _load_secret("META_ACCESS_TOKEN", "meta_token.txt")
        if live_tok:
            published = _resolve_ig_shortcodes(published_path, published, graph_version, live_tok, log_dir=log_dir)
        else:
            log_msg(
                "[meta] Meta live token not connected yet. Add META_ACCESS_TOKEN or .secrets/meta_token.txt "
                "(and optional .secrets/ig_user_id.txt for Reel URL shortcode auto-resolve).",
                level="WARN",
                log_dir=log_dir,
            )

    ig_rows: list[dict[str, Any]] = []
    fb_rows: list[dict[str, Any]] = []

    try:
        ig_rows = _collect_meta_platform(
            platform="instagram",
            plat_cfg=cfg["instagram"],
            graph_version=graph_version,
            id_field="instagram_media_id",
            metric_key="reel_metrics",
            endpoint_suffix="insights",
            fixture_name="instagram_mock.json",
            token_env="META_ACCESS_TOKEN",
            token_file="meta_token.txt",
            mode=mode,
            published=published,
            fixture_dir=fixture_dir,
            log_dir=log_dir,
            fixture_override=ig_fixture_override,
            pull_date=pull_date,
        )
    except Exception as exc:
        log_msg(f"[instagram] unexpected error (continuing to facebook): {exc}", level="WARN", log_dir=log_dir)

    try:
        fb_rows = _collect_meta_platform(
            platform="facebook",
            plat_cfg=cfg["facebook"],
            graph_version=graph_version,
            id_field="facebook_video_id",
            metric_key="reel_metrics",
            endpoint_suffix="video_insights",
            fixture_name="facebook_mock.json",
            token_env="META_PAGE_ACCESS_TOKEN",
            token_file="meta_page_token.txt",
            mode=mode,
            published=published,
            fixture_dir=fixture_dir,
            log_dir=log_dir,
            fixture_override=fb_fixture_override,
            pull_date=pull_date,
        )
    except Exception as exc:
        log_msg(f"[facebook] unexpected error: {exc}", level="WARN", log_dir=log_dir)

    all_rows = ig_rows + fb_rows
    if all_rows and mode != "dry-run":
        save_jsonl_and_latest(all_rows, jsonl_path=jsonl_path, latest_path=latest_path)

    return ig_rows, fb_rows


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules Meta (Instagram + Facebook) Analytics Collector")
    ap.add_argument("--mock", action="store_true", help="Use fixture data into data/mock/ (default)")
    ap.add_argument("--dry-run", action="store_true", help="Print planned requests, send nothing")
    ap.add_argument("--live", action="store_true", help="Call live Meta Graph API")
    ap.add_argument("--check", action="store_true", help="Check Meta credentials and ID readiness without network calls")
    ap.add_argument("--published", type=Path, default=None)
    args = ap.parse_args()

    if args.check:
        status = check_meta_connection(published_path=args.published or DEFAULT_PUBLISHED_PATH)
        print(json.dumps(status, indent=2))
        return 0

    mode = "live" if args.live else ("dry-run" if args.dry_run else "mock")
    ig_rows, fb_rows = collect_meta(mode=mode, published_path=args.published)
    log_msg(f"[meta] Summary: Instagram={len(ig_rows)} records, Facebook={len(fb_rows)} records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
