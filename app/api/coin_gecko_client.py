from typing import Any, Dict, Optional
from app.api.base_client import BaseAPIClient
from app.utils.logger import get_logger

logger = get_logger("coin_gecko_client")

class CoinGeckoClient(BaseAPIClient):
    def __init__(self, base_url: str, timeout: int = 10, retries: int = 3, backoff_factor: float = 0.5):
        super().__init__(base_url=base_url, timeout=timeout, retries=retries, backoff_factor=backoff_factor)
        logger.info("CoinGeckoClient initialized", extra={"base_url": base_url})

    def get_simple_price(self, ids: str, vs_currencies: str = "usd", timeout: Optional[int] = None) -> Dict[str, Any]:
        return self.get("/simple/price", params={"ids": ids, "vs_currencies": vs_currencies}, timeout=timeout)
