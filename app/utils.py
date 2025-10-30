from dateutil import parser as dtp
from datetime import datetime, timezone

def to_dt(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        # часто DexScreener даёт миллисекунды
        try:
            if v > 10_000_000_000:  # ms
                return datetime.fromtimestamp(v/1000, tz=timezone.utc)
            return datetime.fromtimestamp(v, tz=timezone.utc)
        except Exception:
            return None
    if isinstance(v, str):
        try:
            return dtp.parse(v).astimezone(timezone.utc)
        except Exception:
            return None
    if isinstance(v, datetime):
        return v.astimezone(timezone.utc)
    return None

def safe_float(v):
    try:
        return float(v)
    except Exception:
        return None
