from __future__ import annotations
from typing import Optional
from datetime import datetime, timezone, timedelta
from .models import TokenPair

def clamp(x, lo, hi): 
    return max(lo, min(hi, x))

def score_item(x: TokenPair, now: Optional[datetime] = None) -> float:
    now = now or datetime.now(timezone.utc)
    s = 0.0
    # 1) Ликвидность (0..30)
    if x.liquidity_usd is not None:
        if x.liquidity_usd <= 0:
            liq_pts = 0
        elif x.liquidity_usd >= 100_000:
            liq_pts = 30
        else:
            liq_pts = 30 * (x.liquidity_usd / 100_000)
        s += clamp(liq_pts, 0, 30)
    # 2) Объём 24h (0..25)
    if x.volume_h24_usd is not None:
        if x.volume_h24_usd >= 200_000:
            vol_pts = 25
        else:
            vol_pts = 25 * (x.volume_h24_usd / 200_000)
        s += clamp(vol_pts, 0, 25)
    # 3) Изм. цены (умеренный рост по h1/h6) (0..15)
    pc = [p for p in [x.price_change_h1, x.price_change_h6] if p is not None]
    if pc:
        avg = sum(pc)/len(pc)
        if -5 <= avg <= 30:
            s += 15 * ((avg + 5) / 35)  # -5% -> 0, +30% -> 15
        elif avg > 30:
            s += 12  # слишком горячо — немного урежем
    # 4) Возраст пары (0..15): не «только что», и не слишком старая
    if x.pair_created_at:
        age = now - x.pair_created_at
        if timedelta(hours=2) <= age <= timedelta(days=7):
            s += 15
        elif age < timedelta(hours=2):
            s += 5
        else:
            s += 8  # уже не совсем новый
    # 5) Доп. сигнал (-10..+15)
    # Наказание за экстремальную волатильность h1 > +200% или < -60%
    if x.price_change_h1 is not None:
        if x.price_change_h1 > 200:
            s -= 8
        if x.price_change_h1 < -60:
            s -= 6
    return clamp(s, 0, 100)
