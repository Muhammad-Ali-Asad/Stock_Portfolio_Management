from fastapi import APIRouter, Depends, HTTPException
from typing import List
from ..models.stock import Stock, StockInDB
from ..models.user import User
from ..database.mongodb import get_database
from ..utils.auth import get_current_user
from ..utils.stock_recommendations import get_recommended_stocks

router = APIRouter()

@router.get("/", response_model=List[StockInDB])
async def get_all_stocks(db=Depends(get_database)):
    stocks = list(db.stocks.find())
    return stocks

@router.get("/recommendations", response_model=List[StockInDB])
async def get_stock_recommendations(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    user_profile = db.portfolios.find_one({"user_id": current_user.id})
    if not user_profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    recommended_stocks = get_recommended_stocks(
        db,
        risk_appetite=user_profile["risk_appetite"],
        religion=user_profile["religion"],
        ethical_beliefs=user_profile["ethical_beliefs"]
    )
    # Ensure each stock has an 'id' field for response validation
    for stock in recommended_stocks:
        if '_id' in stock:
            stock['id'] = str(stock['_id'])
    return recommended_stocks

@router.get("/search/{ticker}", response_model=StockInDB)
async def search_stock(ticker: str, db=Depends(get_database)):
    stock = db.stocks.find_one({"ticker": ticker.upper()})
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    return stock
