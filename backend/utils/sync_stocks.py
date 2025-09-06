from pymongo import MongoClient
import yfinance as yf
import os
import sys
from datetime import datetime
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from tickers import tickers

def sync_stocks_to_mongodb():
    # MongoDB connection
    client = MongoClient("mongodb://localhost:27017")
    db = client["stock_portfolio"]
    
    # Get stock data using the existing tickers.py
    # If tickers is a function, call it. If it's a list, use directly.
    try:
        stocks_data = tickers()
    except TypeError:
        stocks_data = tickers
    
    # Ensure stocks_data is a list of dicts with 'ticker' and 'name'
    processed_stocks = []
    for item in stocks_data:
        if isinstance(item, dict):
            processed_stocks.append(item)
        elif isinstance(item, str):
            processed_stocks.append({"ticker": item, "name": item})
    
    # Process and store each stock, skipping those that fail
    fetched_count = 0
    for stock in processed_stocks:
        symbol = stock['ticker']
        compliant = stock.get('shariah_compliant', None)
        reason = stock.get('screening_reason', None)
        try:
            ticker_obj = yf.Ticker(symbol)
            info = ticker_obj.info
        except Exception as e:
            print(f"Failed to fetch info for {symbol}: {e}")
            continue
        stock_doc = {
            "ticker": symbol,
            "symbol": symbol.upper(),
            "name": info.get("longName", stock.get("name")),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "country": info.get("country"),
            "marketCap": info.get("marketCap"),
            "priceToBook": info.get("priceToBook"),
            "peRatio": info.get("trailingPE"),
            "dividendYield": info.get("dividendYield"),
            "totalDebt": info.get("totalDebt"),
            "totalAssets": info.get("totalAssets"),
            "totalCash": info.get("totalCash"),
            "totalReceivables": info.get("totalReceivables"),
            "shariah_compliant": compliant,
            "screening_reason": reason,
            "longBusinessSummary": info.get("longBusinessSummary"),
            "createdAt": datetime.utcnow().isoformat(),
            # legacy fields for compatibility
            "price": info.get('currentPrice', 0.0),
            "pe_ratio": info.get('forwardPE', None),
            "esg_score": info.get('esgScore', None),
        }
        db.stocks.update_one(
            {"ticker": symbol},
            {"$set": stock_doc},
            upsert=True
        )
        fetched_count += 1
    print(f"Fetched {fetched_count} out of {len(processed_stocks)} tickers and synced to MongoDB")

if __name__ == "__main__":
    sync_stocks_to_mongodb()
