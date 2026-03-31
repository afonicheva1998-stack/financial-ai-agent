from pydantic import BaseModel
from datetime import datetime

class CurrencyRateResponse(BaseModel):
    id: int
    currency_pair: str
    rate: float
    timestamp: datetime

    class Config:
        from_attributes = True