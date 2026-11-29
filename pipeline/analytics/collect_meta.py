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
REQUIRED_IG_PERMS = ("instagram_basic", "instagram_manage_insights")
REQUIRED_FB_PERMS = ("pages_show_list", "pages_read_engagement", "read_insights")
REQUIRED_IG_PUBLISH_PERMS = ("instagram_content_publish",)
REQUIRED_FB_PUBLISH_PERMS = ("pages_manage_posts",)


def _load_secret(env_var: str, filename: str, secrets_dir: Path = SECRETS_DIR) -> str | None:
    val = os.environ.get(env_var, "").strip()
    if val:
        return val
    p = secrets_dir / filename
    if p.exists():
        txt = p.read_text(encoding="utf-8").strip()
        if txt:
            return txt
    return None


def _token_sanity_issues(tok: str | None) -> list[str]:
    """Catch common paste mistakes (quotes, spaces, placeholder text, too-short string)."""
    if not tok:
        return ["missing"]
    issues: list[str] = []
    if any(ch in tok for ch in ('"', "'", "<", ">", " ", "\n", "\r")):
        issues.append("contains quotes, spaces, brackets, or line breaks")
    if tok.lower().startswith(("your_", "paste_", "eaf...")):
        issues.append("looks like placeholder text")
    if len(tok) < 40:
        issues.append(f"too short ({len(tok)} chars; Meta Graph tokens are normally 100+ chars)")
    return issues


def check_meta_connection(
    config_path: Path = DEFAULT_CONFIG_PATH,
    published_path: Path = DEFAULT_PUBLISHED_PATH,
    secrets_dir: Path = SECRETS_DIR,
) -> dict[str, Any]:
    """Check Meta (Instagram + Facebook) analytics readiness without exposing secrets."""
    cfg = load_config(config_path)
    pub = load_published(published_path)
    raw_tok = _load_secret("META_ACCESS_TOKEN", "meta_token.txt", secrets_dir=secrets_dir)
    ig_tok = bool(raw_tok)
    tok_issues = _token_sanity_issues(raw_tok) if raw_tok else ["missing"]
    ig_uid = bool(_load_secret("IG_USER_ID", "ig_user_id.txt", secrets_dir=secrets_dir))
    fb_uid = bool(_load_secret("FB_PAGE_ID", "fb_page_id.txt", secrets_dir=secrets_dir))
    fb_page_tok = bool(_load_secret("META_PAGE_ACCESS_TOKEN", "meta_page_token.txt", secrets_dir=secrets_dir))
    fb_cfg_enabled = bool((cfg.get("facebook") or {}).get("enabled", False))
    fb_effective_live = fb_cfg_enabled or (fb_page_tok and (fb_uid or any((ep.get("facebook_video_id") or "").strip() for ep in pub.values())))
    ig_ids = sum(1 for ep in pub.values() if str(ep.get("instagram_media_id") or "").isdigit())
    ig_shortcodes = sum(1 for ep in pub.values() if ep.get("instagram_shortcode") and not str(ep.get("instagram_media_id") or "").isdigit())
    fb_ids = sum(1 for ep in pub.values() if (ep.get("facebook_video_id") or "").strip())
    return {
        "graph_api_version": (cfg.get("meta") or {}).get("graph_api_version"),
        "instagram_enabled": bool((cfg.get("instagram") or {}).get("enabled", True)),
        "facebook_enabled_default": fb_cfg_enabled,
        "facebook_live_ready": fb_effective_live,
        "meta_token_present": ig_tok,
        "meta_token_format_ok": (ig_tok and not tok_issues),
        "meta_token_issues": tok_issues if (not ig_tok or tok_issues) else [],
        "ig_user_id_present": ig_uid,
        "fb_page_id_present": fb_uid,
        "fb_page_token_present": fb_page_tok,
        "episodes_with_ig_id": ig_ids,
        "episodes_pending_shortcode_resolve": ig_shortcodes,
        "episodes_with_fb_id": fb_ids,
    }


def setup_and_verify_meta(
    save: bool = True,
    config_path: Path = DEFAULT_CONFIG_PATH,
    secrets_dir: Path = SECRETS_DIR,
    log_dir: Path = DEFAULT_LOG_DIR,
) -> dict[str, Any]:
    """
    Validate META_ACCESS_TOKEN live against Graph API, inspect granted IG + FB scopes,
    discover linked FB Page ID + never-expiring Page token + linked IG Business Account ID,
    optionally save them to .secrets/, and run read-only test reads (zero secrets printed).
    """
    cfg = load_config(config_path)
    ver = _get_graph_api_version(cfg, log_dir=log_dir)
    token = _load_secret("META_ACCESS_TOKEN", "meta_token.txt", secrets_dir=secrets_dir)
    issues = _token_sanity_issues(token)
    if not token or issues:
        return {"ok": False, "error": f"meta_token invalid/missing: {issues}"}

    result: dict[str, Any] = {
        "ok": False,
        "graph_api_version": ver,
        "granted_permissions": [],
        "missing_ig_permissions": list(REQUIRED_IG_PERMS),
        "missing_fb_permissions": list(REQUIRED_FB_PERMS),
        "missing_publish_permissions": list(REQUIRED_IG_PUBLISH_PERMS + REQUIRED_FB_PUBLISH_PERMS),
        "ig_publish_ready": False,
        "fb_publish_ready": False,
        "ig_account_found": False,
        "fb_page_found": False,
        "ig_live_read_ok": False,
        "fb_live_read_ok": False,
        "saved_files": [],
    }

    me_data, me_err = http_get_json(f"https://graph.facebook.com/{ver}/me?fields=id,name&access_token={token}", platform="meta_setup")
    if not me_data or "error" in me_data:
        result["error"] = f"/me lookup failed: {me_err or (me_data or {}).get('error', {}).get('message', 'unknown')}"
        return result
    result["meta_user_name"] = me_data.get("name") or "ok"

    perm_data, _ = http_get_json(f"https://graph.facebook.com/{ver}/me/permissions?access_token={token}", platform="meta_setup")
    granted = {p["permission"] for p in (perm_data or {}).get("data", []) if p.get("status") == "granted" and p.get("permission")}
    result["granted_permissions"] = sorted(granted)
    result["missing_ig_permissions"] = [p for p in REQUIRED_IG_PERMS if p not in granted]
    result["missing_fb_permissions"] = [p for p in REQUIRED_FB_PERMS if p not in granted]
    result["missing_publish_permissions"] = [p for p in (REQUIRED_IG_PUBLISH_PERMS + REQUIRED_FB_PUBLISH_PERMS) if p not in granted]
    result["ig_publish_ready"] = all(p in granted for p in REQUIRED_IG_PUBLISH_PERMS)
    result["fb_publish_ready"] = all(p in granted for p in REQUIRED_FB_PUBLISH_PERMS)
    result["missing_fb_permissions"] = [p for p in REQUIRED_FB_PERMS if p not in granted]

    acct_data, acct_err = http_get_json(
        f"https://graph.facebook.com/{ver}/me/accounts?fields=id,name,access_token,instagram_business_account{{id,username}}&limit=25&access_token={token}",
        platform="meta_setup",
    )
    pages = (acct_data or {}).get("data") or []
    if not pages:
        result["warning"] = (
            "GET /me/accounts returned [] (no Facebook Pages visible). Check `pages_show_list` + `business_management` "
            "permissions and confirm you hold Page Admin/Full Control on the linked Page."
        ) if not acct_err else f"/me/accounts failed: {acct_err}"
    else:
        chosen = next((p for p in pages if p.get("instagram_business_account")), pages[0])
        fb_id = str(chosen.get("id") or "").strip()
        fb_tok = str(chosen.get("access_token") or "").strip()
        ig_biz = chosen.get("instagram_business_account") or {}
        ig_id = str(ig_biz.get("id") or "").strip()
        result["fb_page_name"] = chosen.get("name") or ""
        result["fb_page_found"] = bool(fb_id and fb_tok)
        result["ig_account_found"] = bool(ig_id)
        if ig_biz.get("username"):
            result["ig_username"] = ig_biz["username"]

        if save:
            secrets_dir.mkdir(parents=True, exist_ok=True)
            if fb_id:
                (secrets_dir / "fb_page_id.txt").write_text(fb_id + "\n", encoding="utf-8")
                result["saved_files"].append("fb_page_id.txt")
            if fb_tok:
                (secrets_dir / "meta_page_token.txt").write_text(fb_tok + "\n", encoding="utf-8")
                result["saved_files"].append("meta_page_token.txt")
            if ig_id:
                (secrets_dir / "ig_user_id.txt").write_text(ig_id + "\n", encoding="utf-8")
                result["saved_files"].append("ig_user_id.txt")

        # Live read-only smoke test on IG & FB media endpoints
        ig_check_id = ig_id or _load_secret("IG_USER_ID", "ig_user_id.txt", secrets_dir=secrets_dir)
        if ig_check_id:
            ig_res, _ = http_get_json(f"https://graph.facebook.com/{ver}/{ig_check_id}/media?fields=id,shortcode&limit=1&access_token={token}", platform="instagram")
            result["ig_live_read_ok"] = bool(ig_res and "data" in ig_res and "error" not in ig_res)

        fb_check_id = fb_id or _load_secret("FB_PAGE_ID", "fb_page_id.txt", secrets_dir=secrets_dir)
        fb_check_tok = fb_tok or _load_secret("META_PAGE_ACCESS_TOKEN", "meta_page_token.txt", secrets_dir=secrets_dir)
        if fb_check_id and fb_check_tok:
            fb_res, _ = http_get_json(f"https://graph.facebook.com/{ver}/{fb_check_id}/videos?fields=id&limit=1&access_token={fb_check_tok}", platform="facebook")
            result["fb_live_read_ok"] = bool(fb_res and "data" in fb_res and "error" not in fb_res)

    result["ok"] = bool(
        not result["missing_ig_permissions"]
        and not result["missing_fb_permissions"]
        and result["ig_live_read_ok"]
        and result["fb_live_read_ok"]
    )
    return result


def _resolve_ig_shortcodes(
    published_path: Path,
    published: dict[str, dict[str, Any]],
    graph_version: str,
    token: str,
    log_dir: Path,
    secrets_dir: Path = SECRETS_DIR,
) -> dict[str, dict[str, Any]]:
    """Auto-resolve Instagram Reel shortcodes in published.json to numeric IG Media IDs when IG_USER_ID exists."""
    ig_uid = _load_secret("IG_USER_ID", "ig_user_id.txt", secrets_dir=secrets_dir)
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


def _norm_title_words(s: str) -> set[str]:
    return {w for w in "".join(ch.lower() if ch.isalnum() else " " for ch in (s or "")).split() if len(w) > 2}


def _sync_unlinked_meta_posts(
    published_path: Path,
    published: dict[str, dict[str, Any]],
    graph_version: str,
    user_token: str,
    log_dir: Path,
    secrets_dir: Path = SECRETS_DIR,
) -> dict[str, dict[str, Any]]:
    """Auto-link unlinked IG Reels and FB Videos in published.json by title/caption word match."""
    raw_full = json.loads(published_path.read_text(encoding="utf-8")) if published_path.exists() else {}
    changed = 0

    ig_uid = _load_secret("IG_USER_ID", "ig_user_id.txt", secrets_dir=secrets_dir)
    unlinked_ig = [ep_id for ep_id, ep in published.items() if ep.get("title") and not str(ep.get("instagram_media_id") or "").isdigit()]
    if ig_uid and unlinked_ig:
        ig_data, _ = http_get_json(f"https://graph.facebook.com/{graph_version}/{ig_uid}/media?fields=id,caption,shortcode&limit=25&access_token={user_token}", platform="instagram")
        used_ig = {str(ep.get("instagram_media_id") or "") for ep in published.values()}
        for item in (ig_data or {}).get("data") or []:
            mid = str(item.get("id") or "")
            if not mid or mid in used_ig:
                continue
            cap_first = ((item.get("caption") or "").splitlines() or [""])[0]
            cap_w = _norm_title_words(cap_first)
            for ep_id in unlinked_ig:
                tw = _norm_title_words(published[ep_id].get("title") or "")
                if tw and len(tw & cap_w) >= max(2, len(tw) - 1):
                    published[ep_id]["instagram_media_id"] = mid
                    if isinstance(raw_full.get(ep_id), dict):
                        raw_full[ep_id]["instagram_media_id"] = mid
                    used_ig.add(mid)
                    changed += 1
                    break

    fb_uid = _load_secret("FB_PAGE_ID", "fb_page_id.txt", secrets_dir=secrets_dir)
    fb_tok = _load_secret("META_PAGE_ACCESS_TOKEN", "meta_page_token.txt", secrets_dir=secrets_dir) or user_token
    unlinked_fb = [ep_id for ep_id, ep in published.items() if ep.get("title") and not (ep.get("facebook_video_id") or "").strip()]
    if fb_uid and fb_tok and unlinked_fb:
        fb_data, _ = http_get_json(f"https://graph.facebook.com/{graph_version}/{fb_uid}/videos?fields=id,title,description&limit=25&access_token={fb_tok}", platform="facebook")
        used_fb = {str(ep.get("facebook_video_id") or "") for ep in published.values()}
        for item in (fb_data or {}).get("data") or []:
            vid = str(item.get("id") or "")
            if not vid or vid in used_fb:
                continue
            v_first = ((item.get("title") or item.get("description") or "").splitlines() or [""])[0]
            v_w = _norm_title_words(v_first)
            for ep_id in unlinked_fb:
                tw = _norm_title_words(published[ep_id].get("title") or "")
                if tw and len(tw & v_w) >= max(2, len(tw) - 1):
                    published[ep_id]["facebook_video_id"] = vid
                    if isinstance(raw_full.get(ep_id), dict):
                        raw_full[ep_id]["facebook_video_id"] = vid
                    used_fb.add(vid)
                    changed += 1
                    break

    if changed and raw_full:
        published_path.with_suffix(".json.bak").write_bytes(published_path.read_bytes())
        published_path.write_text(json.dumps(raw_full, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        log_msg(f"[meta] Auto-linked {changed} IG/FB post ID(s) into {published_path.name}.", log_dir=log_dir)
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
    secrets_dir: Path = SECRETS_DIR,
) -> list[dict[str, Any]]:
    """Shared Meta platform collection loop (Instagram or Facebook)."""
    if not plat_cfg.get("enabled", True):
        log_msg(f"[{platform}] disabled by default in config/metrics.json (docs not verified — awaiting Rosh excerpts); skipping.", level="WARN", log_dir=log_dir)
        return []

    metric_list: list[str] = plat_cfg[metric_key]
    is_mock = (mode == "mock")
    token: str | None = None
    if mode == "live":
        token = _load_secret(token_env, token_file, secrets_dir=secrets_dir)
        if not token and platform == "facebook":
            token = _load_secret("META_ACCESS_TOKEN", "meta_token.txt", secrets_dir=secrets_dir)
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
    secrets_dir: Path = SECRETS_DIR,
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
        live_tok = _load_secret("META_ACCESS_TOKEN", "meta_token.txt", secrets_dir=secrets_dir)
        if live_tok:
            published = _resolve_ig_shortcodes(published_path, published, graph_version, live_tok, log_dir=log_dir, secrets_dir=secrets_dir)
            published = _sync_unlinked_meta_posts(published_path, published, graph_version, live_tok, log_dir=log_dir, secrets_dir=secrets_dir)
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
            secrets_dir=secrets_dir,
        )
    except Exception as exc:
        log_msg(f"[instagram] unexpected error (continuing to facebook): {exc}", level="WARN", log_dir=log_dir)

    try:
        fb_cfg = dict(cfg["facebook"])
        # Keep config/metrics.json facebook.enabled=false for T11 mock tests, while auto-enabling live/dry-run FB when Page credentials exist
        if mode != "mock" and not fb_cfg.get("enabled", False):
            has_fb_tok = bool(_load_secret("META_PAGE_ACCESS_TOKEN", "meta_page_token.txt", secrets_dir=secrets_dir))
            has_fb_target = bool(_load_secret("FB_PAGE_ID", "fb_page_id.txt", secrets_dir=secrets_dir) or any((ep.get("facebook_video_id") or "").strip() for ep in published.values()))
            if has_fb_tok and has_fb_target:
                fb_cfg["enabled"] = True
                log_msg("[facebook] Page credentials present -> enabling Facebook collection alongside Instagram.", log_dir=log_dir)
        fb_rows = _collect_meta_platform(
            platform="facebook",
            plat_cfg=fb_cfg,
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
            secrets_dir=secrets_dir,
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
    ap.add_argument("--verify-live", action="store_true", help="With --check: test live Graph API permissions & IG/FB reads (no writes)")
    ap.add_argument("--setup", action="store_true", help="Discover and save IG User ID + FB Page ID + Page token from meta_token.txt")
    ap.add_argument("--published", type=Path, default=None)
    args = ap.parse_args()

    if args.setup:
        res = setup_and_verify_meta(save=True)
        print(json.dumps(res, indent=2))
        return 0 if res.get("ok") else 2

    if args.check:
        status = check_meta_connection(published_path=args.published or DEFAULT_PUBLISHED_PATH)
        if args.verify_live:
            status["live_verify"] = setup_and_verify_meta(save=False)
        print(json.dumps(status, indent=2))
        if args.verify_live and not (status["live_verify"] or {}).get("ok"):
            return 2
        return 0

    mode = "live" if args.live else ("dry-run" if args.dry_run else "mock")
    ig_rows, fb_rows = collect_meta(mode=mode, published_path=args.published)
    log_msg(f"[meta] Summary: Instagram={len(ig_rows)} records, Facebook={len(fb_rows)} records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
