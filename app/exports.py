from __future__ import annotations
import json
import csv
from typing import List
from .models import TokenPair

def to_json(items: List[TokenPair], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump([i.model_dump(mode="json") for i in items], f, ensure_ascii=False, indent=2)

def to_csv(items: List[TokenPair], path: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source","chain","dex","pair_address","token_address","token_symbol","token_name",
                    "price_usd","liquidity_usd","fdv_usd","market_cap_usd","volume_h24_usd",
                    "price_change_h1","price_change_h6","price_change_h24","pair_created_at",
                    "token_created_at","holders_top10_share","score"])
        for x in items:
            w.writerow([x.source,x.chain,x.dex,x.pair_address,x.token_address,x.token_symbol,x.token_name,
                        x.price_usd,x.liquidity_usd,x.fdv_usd,x.market_cap_usd,x.volume_h24_usd,
                        x.price_change_h1,x.price_change_h6,x.price_change_h24,
                        x.pair_created_at.isoformat() if x.pair_created_at else None,
                        x.token_created_at.isoformat() if x.token_created_at else None,
                        x.holders_top10_share,x.score])
