#!/usr/bin/env python3
"""
Pocket Rules – T11 Shared Analytics Utilities (`pipeline/analytics/common.py`)
===============================================================================
Centralizes config loading, secret-safe logging, HTTP backoff/error mapping,
UTC+IST timestamps, jsonl backups, and idempotent upsert logic.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DEFAULT_CONFIG_PATH = HERE / "config" / "metrics.json"
DEFAULT_FIXTURE_DIR = HERE / "tests" / "fixtures"
DEFAULT_LOG_DIR = HERE / "logs"

DEFAULT_PUBLISHED_PATH = ROOT / "data" / "published.json"
DEFAULT_ANALYTICS_JSONL = ROOT / "data" / "analytics.jsonl"
DEFAULT_ANALYTICS_LATEST = ROOT / "data" / "analytics_latest.json"

DEFAULT_MOCK_DIR = ROOT / "data" / "mock"
MOCK_PUBLISHED_PATH = DEFAULT_FIXTURE_DIR / "published_mock.json"
MOCK_ANALYTICS_JSONL = DEFAULT_MOCK_DIR / "analytics.jsonl"
MOCK_ANALYTICS_LATEST = DEFAULT_MOCK_DIR / "analytics_latest.json"
MOCK_OUTLIERS_MD = DEFAULT_MOCK_DIR / "competitor_outliers.md"

SCHEMA_VERSION = "1.0"
TOO_NEW_HOURS = 48
IST = timezone(timedelta(hours=5, minutes=30))

_SECRET_RE = re.compile(
    r"(access_token=|key=|Bearer\s+)[^\s&\"']+",
    re.IGNORECASE,
)


def redact_secrets(text: str) -> str:
    """Redact tokens/API keys before logging or printing."""
    return _SECRET_RE.sub(r"\1REDACTED", text)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def now_ist() -> datetime:
    return datetime.now(IST)


def format_timestamps(dt_utc: datetime | None = None) -> tuple[str, str]:
    dt = dt_utc or now_utc()
    return dt.isoformat(), dt.astimezone(IST).isoformat()


def log_msg(msg: str, level: str = "INFO", log_dir: Path = DEFAULT_LOG_DIR) -> None:
    """Print and append timestamped UTC/IST line to analytics.log (tokens redacted)."""
    safe_msg = redact_secrets(str(msg))
    ts_utc, ts_ist = format_timestamps()
    line = f"[{ts_ist} IST | {ts_utc}] [{level}] {safe_msg}"
    print(f"[{level}] {safe_msg}")
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "analytics.log"
        with log_file.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """Load metrics config. Fatal config error exits non-zero (code 2)."""
    if not config_path.exists():
        log_msg(f"FATAL CONFIG ERROR: missing {config_path}", level="ERROR")
        sys.exit(2)
    try:
        cfg = json.loads(config_path.read_text(encoding="utf-8"))
    except Exception as exc:
        log_msg(f"FATAL CONFIG ERROR: invalid JSON in {config_path}: {exc}", level="ERROR")
        sys.exit(2)
    for section in ("youtube", "instagram", "facebook"):
        if section not in cfg:
            log_msg(f"FATAL CONFIG ERROR: missing '{section}' in {config_path}", level="ERROR")
            sys.exit(2)
    return cfg


def load_published(published_path: Path = DEFAULT_PUBLISHED_PATH) -> dict[str, dict[str, Any]]:
    """
    Load published episode registry. Exits non-zero (code 2) if file is corrupt JSON.
    Filters out metadata keys starting with '_'.
    """
    if not published_path.exists():
        return {}
    try:
        raw = json.loads(published_path.read_text(encoding="utf-8"))
    except Exception as exc:
        log_msg(f"FATAL CONFIG ERROR: invalid JSON in {published_path}: {exc}", level="ERROR")
        sys.exit(2)
    if not isinstance(raw, dict):
        log_msg(f"FATAL CONFIG ERROR: {published_path} root must be a JSON object", level="ERROR")
        sys.exit(2)
    return {
        k: v for k, v in raw.items()
        if not k.startswith("_") and isinstance(v, dict)
    }


def has_any_platform_id(published: dict[str, dict[str, Any]], key: str) -> bool:
    return any(bool((ep.get(key) or "").strip()) for ep in published.values())


def is_too_new(posted_at_utc: str | None, hours: int = TOO_NEW_HOURS) -> bool:
    """Return True when video was posted less than 48 hours ago."""
    if not posted_at_utc:
        return False
    try:
        posted = datetime.fromisoformat(posted_at_utc.replace("Z", "+00:00"))
        if posted.tzinfo is None:
            posted = posted.replace(tzinfo=timezone.utc)
        return (now_utc() - posted) < timedelta(hours=hours)
    except Exception:
        return False


def load_jsonl_rows(jsonl_path: Path = DEFAULT_ANALYTICS_JSONL) -> list[dict[str, Any]]:
    if not jsonl_path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            rows.append(json.loads(s))
        except json.JSONDecodeError:
            log_msg(f"Skipping corrupt JSONL line in {jsonl_path}", level="WARN")
    return rows


def backup_jsonl(jsonl_path: Path = DEFAULT_ANALYTICS_JSONL) -> None:
    """Back up analytics.jsonl before every write."""
    if jsonl_path.exists():
        bak = jsonl_path.with_suffix(".jsonl.bak")
        bak.write_bytes(jsonl_path.read_bytes())


def upsert_rows(existing: list[dict[str, Any]], new_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Idempotent upsert keyed by (episode_id, platform, pull_date)."""
    rows = list(existing)
    index_by_key: dict[tuple[Any, Any, Any], int] = {}
    for i, r in enumerate(rows):
        k = (r.get("episode_id"), r.get("platform"), r.get("pull_date"))
        index_by_key[k] = i
    for nr in new_rows:
        k = (nr.get("episode_id"), nr.get("platform"), nr.get("pull_date"))
        if k in index_by_key:
            rows[index_by_key[k]] = nr
        else:
            index_by_key[k] = len(rows)
            rows.append(nr)
    return rows


def save_jsonl_and_latest(
    new_rows: list[dict[str, Any]],
    jsonl_path: Path = DEFAULT_ANALYTICS_JSONL,
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
) -> list[dict[str, Any]]:
    """Backup jsonl, upsert new rows, write jsonl and lightweight analytics_latest.json."""
    existing = load_jsonl_rows(jsonl_path)
    merged = upsert_rows(existing, new_rows)
    backup_jsonl(jsonl_path)
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    with jsonl_path.open("w", encoding="utf-8") as f:
        for r in merged:
            f.write(json.dumps(r) + "\n")

    ts_utc, ts_ist = format_timestamps()
    latest_payload = {
        "schema_version": SCHEMA_VERSION,
        "updated_at_utc": ts_utc,
        "updated_at_ist": ts_ist,
        "recent_pulls": merged[-20:],
    }
    latest_path.write_text(json.dumps(latest_payload, indent=2), encoding="utf-8")
    return merged


def make_null_row(
    episode_id: str,
    platform: str,
    reason: str,
    pull_date: str | None = None,
    is_mock: bool = False,
) -> dict[str, Any]:
    ts_utc, ts_ist = format_timestamps()
    pdate = pull_date or now_utc().strftime("%Y-%m-%d")
    return {
        "schema_version": SCHEMA_VERSION,
        "episode_id": episode_id,
        "platform": platform,
        "pull_date": pdate,
        "pull_time_utc": ts_utc,
        "pull_time_ist": ts_ist,
        "is_mock": is_mock,
        "metrics": None,
        "null_reason": reason,
    }


def make_metric_row(
    episode_id: str,
    platform: str,
    metrics: dict[str, Any],
    pull_date: str | None = None,
    is_mock: bool = False,
) -> dict[str, Any]:
    ts_utc, ts_ist = format_timestamps()
    pdate = pull_date or now_utc().strftime("%Y-%m-%d")
    return {
        "schema_version": SCHEMA_VERSION,
        "episode_id": episode_id,
        "platform": platform,
        "pull_date": pdate,
        "pull_time_utc": ts_utc,
        "pull_time_ist": ts_ist,
        "is_mock": is_mock,
        "metrics": metrics,
        "null_reason": None,
    }


def parse_api_error(
    status_code: int | None,
    payload: dict[str, Any] | None,
    body_text: str = "",
    platform: str = "platform",
    log_dir: Path = DEFAULT_LOG_DIR,
) -> str:
    """
    Classify HTTP / Graph / Google API errors into normalized null_reason codes:
      expired_token | missing_permission | rate_limit_or_5xx | deleted_or_private |
      under_100_followers | api_error
    """
    err = (payload or {}).get("error") or {}
    msg = (err.get("message") or body_text or "").lower()
    err_code = err.get("code")
    subcode = err.get("error_subcode")

    if status_code == 401 or err_code in (190, 102, 467, 492) or "expired" in msg or "invalid authentication" in msg or ("oauth" in msg and "invalid" in msg):
        log_msg(f"[{platform}] token expired, Rosh must refresh", level="WARN", log_dir=log_dir)
        return "expired_token"

    if status_code == 403 or err_code in (10, 200, 299) or "permission" in msg or "insufficient" in msg:
        log_msg(f"[{platform}] missing permission: {msg[:120]}", level="WARN", log_dir=log_dir)
        return "missing_permission"

    if status_code == 404 or "not found" in msg or "deleted" in msg or "private" in msg or subcode == 33:
        log_msg(f"[{platform}] deleted or private video/media", level="WARN", log_dir=log_dir)
        return "deleted_or_private"

    if "100 followers" in msg or ("minimum" in msg and "follower" in msg) or subcode == 2108006:
        log_msg(f"[{platform}] metrics unavailable under 100 followers", level="WARN", log_dir=log_dir)
        return "under_100_followers"

    if status_code in (429, 500, 502, 503, 504):
        return "rate_limit_or_5xx"

    log_msg(f"[{platform}] API error ({status_code}): {msg[:120]}", level="WARN", log_dir=log_dir)
    return "api_error"


def http_get_json(
    url: str,
    headers: dict[str, str] | None = None,
    platform: str = "api",
    max_tries: int = 3,
    dry_run: bool = False,
    backoff_base_sec: float = 1.0,
) -> tuple[dict[str, Any] | None, str | None]:
    """
    Execute HTTP GET with max 3 tries exponential backoff on 429/5xx.
    Returns (data, error_reason). error_reason is None on success.
    """
    if dry_run:
        log_msg(f"[{platform}] [DRY-RUN] GET {redact_secrets(url)[:140]}")
        return None, "dry_run"

    hdrs = headers or {}
    last_reason = "api_error"
    for attempt in range(max_tries):
        try:
            req = urllib.request.Request(url, headers=hdrs)
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, dict) and "error" in data:
                    reason = parse_api_error(resp.status, data, platform=platform)
                    return None, reason
                return data, None
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(body)
            except Exception:
                parsed = None
            reason = parse_api_error(exc.code, parsed, body_text=body, platform=platform)
            last_reason = reason
            if exc.code in (429, 500, 502, 503, 504):
                if attempt < max_tries - 1 and backoff_base_sec > 0:
                    wait = backoff_base_sec * (2 ** attempt)
                    log_msg(f"[{platform}] HTTP {exc.code}, backing off {wait:.1f}s (try {attempt+1}/{max_tries})", level="WARN")
                    time.sleep(wait)
                elif attempt < max_tries - 1:
                    log_msg(f"[{platform}] HTTP {exc.code} retry {attempt+1}/{max_tries}", level="WARN")
                continue
            return None, reason
        except urllib.error.URLError as exc:
            log_msg(f"[{platform}] no internet or network unreachable: {exc.reason}", level="WARN")
            return None, "no_internet"
        except TimeoutError:
            log_msg(f"[{platform}] network timeout", level="WARN")
            return None, "no_internet"
        except Exception as exc:
            log_msg(f"[{platform}] unexpected network error: {exc}", level="WARN")
            return None, "api_error"

    log_msg(f"[{platform}] exhausted {max_tries} retries ({last_reason}), skipping.", level="WARN")
    return None, last_reason
