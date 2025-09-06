def get_recommended_stocks(db, risk_appetite: str, religion: str, ethical_beliefs: list):
    # Base query for stocks collection
    query = {}
    
    # Apply risk-based filters
    if risk_appetite == "low":
        query["marketCap"] = {"$gt": 10000000000}  # Large cap stocks
    elif risk_appetite == "medium":
        query["marketCap"] = {"$gt": 2000000000}  # Mid cap stocks
    
    # Apply ethical/religious filters
    excluded_sectors = []
    
    if "shariah_compliant" in ethical_beliefs:
        excluded_sectors.extend(["Banking-Traditional", "Alcohol", "Gambling"])
    
    if "no_alcohol" in ethical_beliefs:
        excluded_sectors.append("Alcohol")
    
    if "no_gambling" in ethical_beliefs:
        excluded_sectors.append("Gambling")
    
    if excluded_sectors:
        query["sector"] = {"$nin": excluded_sectors}
    
    # Get filtered stocks
    stocks = list(db.stocks.find(query).limit(10))
    return stocks
