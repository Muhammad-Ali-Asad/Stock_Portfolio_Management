from fastapi import APIRouter, Depends, HTTPException
from typing import List
from ..models.portfolio import PortfolioItem, PortfolioSummary
from ..models.user import User
from ..database.mongodb import get_database
from ..utils.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[PortfolioItem])
async def get_portfolio(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    # Only return actual portfolio items, not profile documents
    portfolio_items = list(db.portfolios.find({"user_id": current_user.id, "ticker": {"$exists": True}}))
    return portfolio_items

@router.post("/add", response_model=PortfolioItem)
async def add_to_portfolio(
    item: PortfolioItem,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    item_dict = item.dict()
    item_dict["user_id"] = current_user.id
    db.portfolios.insert_one(item_dict)
    return item_dict

@router.delete("/{ticker}")
async def remove_from_portfolio(
    ticker: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    result = db.portfolios.delete_one({
        "user_id": current_user.id,
        "ticker": ticker.upper()
    })
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Stock not found in portfolio")
    return {"message": "Stock removed from portfolio"}

@router.get("/summary", response_model=PortfolioSummary)
async def get_portfolio_summary(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    portfolio_items = list(db.portfolios.find({"user_id": current_user.id}))
    total_value = sum(item["current_price"] * item["quantity"] for item in portfolio_items)
    total_cost = sum(item["buy_price"] * item["quantity"] for item in portfolio_items)
    total_gain_loss = total_value - total_cost
    return {
        "total_value": total_value,
        "total_cost": total_cost,
        "total_gain_loss": total_gain_loss,
        "gain_loss_percentage": (total_gain_loss / total_cost * 100) if total_cost > 0 else 0
    }
