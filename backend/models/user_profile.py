from pydantic import BaseModel
from typing import Optional
from enum import Enum

class RiskAppetite(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class IncomeRange(str, Enum):
    LOW = "0-50000"
    MEDIUM = "50001-100000"
    HIGH = "100001+"

class UserProfile(BaseModel):
    income_range: IncomeRange
    risk_appetite: RiskAppetite
    investment_duration: int  # in months
    religion: Optional[str]
    ethical_beliefs: list[str]  # e.g., ["shariah_compliant", "no_alcohol", "no_gambling"]
