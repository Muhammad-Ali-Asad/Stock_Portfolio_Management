from pydantic import BaseModel
from datetime import datetime

class PortfolioItem(BaseModel):
    ticker: str
    quantity: float
    buy_price: float
    buy_date: datetime
    current_price: float

class PortfolioSummary(BaseModel):
    total_value: float
    total_cost: float
    total_gain_loss: float
    gain_loss_percentage: float
