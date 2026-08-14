import sys
import json
from app.config.settings import settings
from app.api.coin_gecko_client import CoinGeckoClient
from app.signals.models import Signal
from app.utils.logger import get_logger
from typing import List

logger = get_logger("main")

def build_signals_from_prices(source: str, prices: dict) -> List[Signal]:
    signals = []
    for coin_id, info in prices.items():
        symbol = coin_id.upper()
        usd = None
        if isinstance(info, dict):
            usd = info.get("usd")
        elif isinstance(info, (int, float)):
            usd = float(info)
        if usd is None:
            logger.warning("No USD price for coin", extra={"coin_id": coin_id, "info": info})
            continue
        s = Signal.from_market_price(source=source, symbol=symbol, price=usd)
        signals.append(s)
    return signals

def main(argv):
    client = CoinGeckoClient(
        base_url=str(settings.coingecko_base_url),
        timeout=settings.api_timeout,
        retries=settings.api_retries,
        backoff_factor=settings.api_backoff_factor,
    )

    coins = "bitcoin,ethereum"
    if len(argv) > 1:
        coins = argv[1]

    try:
        data = client.get_simple_price(ids=coins, vs_currencies="usd")
        signals = build_signals_from_prices(source="CoinGecko", prices=data)
        for s in signals:
            print(json.dumps(s.as_dict(), ensure_ascii=False))
        return 0
    except Exception as e:
        logger.error("Unhandled error in main: %s", e, exc_info=True)
        print(f"Error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
