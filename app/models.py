from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class TokenPair(BaseModel):
    source: str            # ex: 'dexscreener'
    chain: str             # ex: 'eth', 'bsc'
    dex: Optional[str]     # ex: 'UniswapV2'
    pair_address: Optional[str]
    token_address: Optional[str]
    token_symbol: Optional[str]
    token_name: Optional[str]

    price_usd: Optional[float]
    liquidity_usd: Optional[float]
    fdv_usd: Optional[float]
    market_cap_usd: Optional[float]

    volume_h24_usd: Optional[float]
    price_change_h1: Optional[float]
    price_change_h6: Optional[float]
    price_change_h24: Optional[float]

    pair_created_at: Optional[datetime]
    token_created_at: Optional[datetime]  # при наличии из внешних источников (etherscan)

    holders_top10_share: Optional[float]  # 0..1, при наличии (etherscan)

    score: Optional[float]

