from pydantic import BaseModel
from typing import Optional, List

class Stock(BaseModel):
    ticker: str
    symbol: str
    name: str
    sector: Optional[str]
    industry: Optional[str]
    country: Optional[str]
    marketCap: Optional[float]
    priceToBook: Optional[float]
    peRatio: Optional[float]
    dividendYield: Optional[float]
    totalDebt: Optional[float]
    totalAssets: Optional[float]
    totalCash: Optional[float]
    totalReceivables: Optional[float]
    shariah_compliant: Optional[bool]
    screening_reason: Optional[str]
    longBusinessSummary: Optional[str]
    createdAt: Optional[str]  # You can use `datetime` instead of `str` if you want automatic parsing
    price: float
    pe_ratio: Optional[float]
    esg_score: Optional[float]

class StockInDB(Stock):
    id: str
