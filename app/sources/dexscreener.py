from __future__ import annotations
import requests
from typing import List, Iterable, Optional
from datetime import datetime, timezone
from ..models import TokenPair
from ..utils import to_dt, safe_float

DEX_API = "https://api.dexscreener.com/latest/dex"

# Карта синонимов сетей в краткие ключи
CHAIN_ALIASES = {
    "ethereum": "eth", "eth": "eth",
    "bsc": "bsc", "binance": "bsc",
    "solana": "sol",
    "polygon": "polygon", "matic": "polygon",
    "base": "base",
    "arbitrum": "arbitrum", "arb": "arbitrum",
    "optimism": "optimism", "op": "optimism",
    "avalanche": "avax", "avax": "avax",
    "fantom": "ftm", "ftm": "ftm",
}

def alias_chain(c: str) -> str:
    return CHAIN_ALIASES.get(c.lower(), c.lower())

def fetch_new_pairs(chain_keys: Iterable[str]) -> List[TokenPair]:
    out: List[TokenPair] = []
    for ck in chain_keys:
        ck = alias_chain(ck)
        # DexScreener: /pairs/{chain}?page=1  — также есть /new-pairs/all
        # Используем “новые пары” по конкретной цепочке
        url = f"{DEX_API}/new-pairs/{ck}"
        r = requests.get(url, timeout=20, headers={"User-Agent": "new-token-finder/1.0"})
        if r.status_code != 200:
            continue
        data = r.json()
        pairs = data.get("pairs") or []
        for p in pairs:
            # Документация DexScreener возвращает разные поля в зависимости от DEX/chain
            # Пробуем аккуратно собрать базовые метрики
            pair_address = p.get("pairAddress") or p.get("pairAddressV2") or p.get("pairAddressV3")
            baseToken = (p.get("baseToken") or {})  # dict: {address, name, symbol}
            token_address = baseToken.get("address")
            token_symbol = baseToken.get("symbol")
            token_name = baseToken.get("name")
            dex = (p.get("dexId") or p.get("dex") or None)
            liq_usd = safe_float(((p.get("liquidity") or {}) .get("usd")))
            vol24 = safe_float(((p.get("volume") or {}) .get("h24")))
            pc_h1 = safe_float(((p.get("priceChange") or {}) .get("h1")))
            pc_h6 = safe_float(((p.get("priceChange") or {}) .get("h6")))
            pc_h24 = safe_float(((p.get("priceChange") or {}) .get("h24")))
            fdv = safe_float(p.get("fdv"))
            mcap = safe_float(p.get("marketCap"))
            price_usd = safe_float(p.get("priceUsd"))
            created_at = to_dt(p.get("pairCreatedAt"))  # ms epoch

            out.append(TokenPair(
                source="dexscreener",
                chain=ck,
                dex=dex,
                pair_address=pair_address,
                token_address=token_address,
                token_symbol=token_symbol,
                token_name=token_name,
                price_usd=price_usd,
                liquidity_usd=liq_usd,
                fdv_usd=fdv,
                market_cap_usd=mcap,
                volume_h24_usd=vol24,
                price_change_h1=pc_h1,
                price_change_h6=pc_h6,
                price_change_h24=pc_h24,
                pair_created_at=created_at,
            ))
    return out
