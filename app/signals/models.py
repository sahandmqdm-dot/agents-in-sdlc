from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime, timezone
from uuid import uuid4

class Signal(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    source: str
    symbol: str
    exchange: Optional[str] = None
    timeframe: Optional[str] = None
    side: Optional[str] = None
    entry: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[List[float]] = None
    leverage: Optional[float] = 1.0
    confidence: Optional[float] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    strategy: Optional[str] = None
    status: str = "NEW"

    @validator("symbol")
    def uppercase_symbol(cls, v: str) -> str:
        if not v:
            raise ValueError("symbol must be provided")
        return v.strip().upper()

    @validator("confidence")
    def confidence_range(cls, v: Optional[float]) -> Optional[float]:
        if v is None:
            return v
        if not (0.0 <= v <= 1.0):
            raise ValueError("confidence must be between 0.0 and 1.0")
        return v

    def as_dict(self) -> dict:
        d = self.dict()
        d["timestamp"] = self.timestamp.isoformat()
        return d

    @classmethod
    def from_market_price(cls, source: str, symbol: str, price: float, **kwargs):
        return cls(source=source, symbol=symbol, entry=price, **kwargs)
