import responses
from app.api.coin_gecko_client import CoinGeckoClient
from app.signals.models import Signal

BASE = "https://api.test.local"

@responses.activate
def test_get_simple_price_and_signal_creation():
    client = CoinGeckoClient(base_url=BASE, retries=1, backoff_factor=0)
    responses.add(
        responses.GET,
        f"{BASE}/simple/price?ids=bitcoin&vs_currencies=usd",
        json={"bitcoin": {"usd": 12345.67}},
        status=200
    )

    data = client.get_simple_price(ids="bitcoin", vs_currencies="usd")
    assert "bitcoin" in data
    assert data["bitcoin"]["usd"] == 12345.67

    s = Signal.from_market_price(source="CoinGeckoTest", symbol="BTC", price=12345.67, confidence=0.8)
    assert s.symbol == "BTC"
    assert s.entry == 12345.67
    assert 0.0 <= s.confidence <= 1.0
