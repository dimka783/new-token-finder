from app.models import TokenPair
from app.scoring import score_item
from datetime import datetime, timedelta, timezone

def test_score_basic():
    now = datetime.now(timezone.utc)
    x = TokenPair(
        source="dexscreener", chain="eth", dex="uniswap",
        pair_address="0xabc", token_address="0xdef",
        token_symbol="TEST", token_name="Test",
        price_usd=0.1, liquidity_usd=50000, fdv_usd=1000000, market_cap_usd=1000000,
        volume_h24_usd=80000, price_change_h1=5, price_change_h6=10, price_change_h24=20,
        pair_created_at=now - timedelta(hours=4)
    )
    s = score_item(x, now=now)
    assert 30 <= s <= 100
