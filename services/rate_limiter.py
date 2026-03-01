"""Simple in-memory rate limiter for guest users (resets on restart)."""
from datetime import datetime, date
from collections import defaultdict

# { ip: { "date": "2026-03-01", "count": 2 } }
_guest_counts: dict[str, dict] = defaultdict(lambda: {"date": "", "count": 0})

GUEST_DAILY_LIMIT = 3


def check_guest_limit(ip: str) -> bool:
    today = str(date.today())
    record = _guest_counts[ip]
    if record["date"] != today:
        record["date"] = today
        record["count"] = 0
    return record["count"] < GUEST_DAILY_LIMIT


def increment_guest_count(ip: str) -> None:
    today = str(date.today())
    record = _guest_counts[ip]
    if record["date"] != today:
        record["date"] = today
        record["count"] = 0
    record["count"] += 1
