from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, stocks, portfolio, user_profile
import requests
from datetime import datetime
from .models.user import UserCreate, UserInDB
from .utils.auth import get_password_hash, create_access_token
from .database.mongodb import get_database
from .config import settings
from bson import ObjectId
from datetime import timedelta
from .models.user_profile import UserProfile, RiskAppetite, IncomeRange
from .models.user import User
from .utils.auth import get_current_user
from jose import jwt
from .config import settings
from fastapi import status, HTTPException
from .models.user import TokenData
from jose import JWTError
from .utils.auth import verify_password
from .utils.stock_recommendations import get_recommended_stocks

app = FastAPI(title="Stock Portfolio Management API")
templates = Jinja2Templates(directory="backend/templates")
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(stocks.router, prefix="/api/stocks", tags=["Stocks"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["Portfolio"])
app.include_router(user_profile.router, prefix="/api/profile", tags=["User Profile"])

# --- Profile Setup Page ---
@app.get("/profile")
async def profile_get(request: Request):
    return templates.TemplateResponse("profile.html", {"request": request, "message": None, "error": None})

@app.post("/profile")
async def profile_post(request: Request, income_range: str = Form(...), risk_appetite: str = Form(...), investment_duration: int = Form(...), religion: str = Form(None), ethical_beliefs: list = Form([])):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse("profile.html", {"request": request, "message": None, "error": "Not authenticated"})
    # Get user from token
    db_gen = get_database()
    db = next(db_gen)
    try:
        # Use get_current_user logic
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm]
            )
            email = payload.get("sub")
            if email is None:
                raise credentials_exception
            token_data = TokenData(email=email)
        except JWTError:
            return templates.TemplateResponse("profile.html", {"request": request, "message": None, "error": "Invalid token"})
        user = db.users.find_one({"email": token_data.email})
        if user is None:
            return templates.TemplateResponse("profile.html", {"request": request, "message": None, "error": "User not found"})
        user_id = user.get("id") or str(user.get("_id"))
        # Prepare profile data
        profile_dict = {
            "income_range": income_range,
            "risk_appetite": risk_appetite,
            "investment_duration": int(investment_duration),
            "religion": religion,
            "ethical_beliefs": ethical_beliefs if isinstance(ethical_beliefs, list) else [ethical_beliefs],
            "user_id": user_id
        }
        # Update or insert profile
        db.portfolios.update_one(
            {"user_id": user_id},
            {"$set": profile_dict},
            upsert=True
        )
        return templates.TemplateResponse("profile.html", {"request": request, "message": "Profile updated successfully!", "error": None})
    except Exception as e:
        return templates.TemplateResponse("profile.html", {"request": request, "message": None, "error": f"Failed to update profile: {e}"})
    finally:
        try:
            db_gen.close()
        except Exception:
            pass

# --- Portfolio Page ---
@app.get("/portfolio")
async def portfolio_get(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse("portfolio.html", {"request": request, "portfolio": [], "message": None, "error": "Not authenticated"})
    db_gen = get_database()
    db = next(db_gen)
    try:
        # Extract user from token
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm]
            )
            email = payload.get("sub")
            if email is None:
                raise credentials_exception
            token_data = TokenData(email=email)
        except JWTError:
            return templates.TemplateResponse("portfolio.html", {"request": request, "portfolio": [], "message": None, "error": "Invalid token"})
        user = db.users.find_one({"email": token_data.email})
        if user is None:
            return templates.TemplateResponse("portfolio.html", {"request": request, "portfolio": [], "message": None, "error": "User not found"})
        user_id = user.get("id") or str(user.get("_id"))
        # Fetch portfolio items (only those with a ticker)
        portfolio_items = list(db.portfolios.find({"user_id": user_id, "ticker": {"$exists": True}}))
        return templates.TemplateResponse("portfolio.html", {"request": request, "portfolio": portfolio_items, "message": None, "error": None})
    except Exception as e:
        return templates.TemplateResponse("portfolio.html", {"request": request, "portfolio": [], "message": None, "error": f"Failed to load portfolio: {e}"})
    finally:
        try:
            db_gen.close()
        except Exception:
            pass

# --- Recommendations Page ---
@app.get("/recommendations")
async def recommendations_get(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "Not authenticated"})
    db_gen = get_database()
    db = next(db_gen)
    try:
        # Extract user from token
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm]
            )
            email = payload.get("sub")
            if email is None:
                raise credentials_exception
            token_data = TokenData(email=email)
        except JWTError:
            return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "Invalid token"})
        user = db.users.find_one({"email": token_data.email})
        if user is None:
            return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "User not found"})
        user_id = user.get("id") or str(user.get("_id"))
        # Fetch user profile
        profile = db.portfolios.find_one({"user_id": user_id, "income_range": {"$exists": True}})
        if not profile:
            return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "Please complete your profile first."})
        # Generate recommendations
        stocks = get_recommended_stocks(db, profile.get("risk_appetite"), profile.get("religion"), profile.get("ethical_beliefs", []))
        return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": stocks, "message": None, "error": None})
    except Exception as e:
        return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": f"Failed to load recommendations: {e}"})
    finally:
        try:
            db_gen.close()
        except Exception:
            pass

@app.post("/recommendations")
async def recommendations_post(request: Request, ticker: str = Form(...), quantity: float = Form(...)):
    token = request.cookies.get("access_token")
    if not token:
        return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "Not authenticated"})
    db_gen = get_database()
    db = next(db_gen)
    try:
        # Extract user from token
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm]
            )
            email = payload.get("sub")
            if email is None:
                raise credentials_exception
            token_data = TokenData(email=email)
        except JWTError:
            return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "Invalid token"})
        user = db.users.find_one({"email": token_data.email})
        if user is None:
            return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "User not found"})
        user_id = user.get("id") or str(user.get("_id"))
        # Fetch user profile
        profile = db.portfolios.find_one({"user_id": user_id, "income_range": {"$exists": True}})
        if not profile:
            return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": "Please complete your profile first."})
        # Generate recommendations
        stocks = get_recommended_stocks(db, profile.get("risk_appetite"), profile.get("religion"), profile.get("ethical_beliefs", []))
        stock = next((s for s in stocks if s["ticker"] == ticker), None)
        if not stock:
            return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": stocks, "message": None, "error": "Stock not found."})
        # Add to portfolio
        portfolio_item = {
            "ticker": ticker,
            "quantity": quantity,
            "buy_price": stock["price"],
            "buy_date": datetime.now().isoformat(),
            "current_price": stock["price"],
            "user_id": user_id
        }
        db.portfolios.insert_one(portfolio_item)
        return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": stocks, "message": f"Added {quantity} shares of {ticker} to portfolio!", "error": None})
    except Exception as e:
        return templates.TemplateResponse("recommendations.html", {"request": request, "stocks": [], "message": None, "error": f"Failed to add stock to portfolio: {e}"})
    finally:
        try:
            db_gen.close()
        except Exception:
            pass

# Jinja2 Frontend routes
@app.get("/login")
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@app.post("/login")
async def login_post(request: Request, email: str = Form(...), password: str = Form(...)):
    db_gen = get_database()
    db = next(db_gen)
    try:
        user = db.users.find_one({"email": email})
        if not user or not verify_password(password, user.get("hashed_password", "")):
            return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})
        access_token = create_access_token(
            data={"sub": email},
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )
        resp = RedirectResponse(url="/profile", status_code=302)
        resp.set_cookie(key="access_token", value=access_token)
        return resp
    except Exception as e:
        return templates.TemplateResponse("login.html", {"request": request, "error": f"Login failed: {e}"})
    finally:
        try:
            db_gen.close()
        except Exception:
            pass

@app.get("/register")
async def register_get(request: Request):
    return templates.TemplateResponse("register.html", {"request": request, "error": None})


@app.post("/register")
async def register_post(request: Request, full_name: str = Form(...), email: str = Form(...), password: str = Form(...)):
    # Directly access the database
    db_gen = get_database()
    db = next(db_gen)
    try:
        # Check if user exists
        if db.users.find_one({"email": email}):
            return templates.TemplateResponse("register.html", {"request": request, "error": "Email already registered"})
        # Create new user
        hashed_password = get_password_hash(password)
        user_dict = {"email": email, "full_name": full_name, "password": password}
        user_dict["id"] = str(ObjectId())
        user_in_db = UserInDB(**user_dict, hashed_password=hashed_password)
        db.users.insert_one(user_in_db.dict())
        # Create access token
        access_token = create_access_token(
            data={"sub": email},
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )
        resp = RedirectResponse(url="/profile", status_code=302)
        resp.set_cookie(key="access_token", value=access_token)
        return resp
    except Exception as e:
        return templates.TemplateResponse("register.html", {"request": request, "error": f"Registration failed: {e}"})
    finally:
        try:
            db_gen.close()
        except Exception:
            pass

@app.post("/logout")
async def logout(request: Request):
    resp = RedirectResponse(url="/login", status_code=302)
    resp.delete_cookie(key="access_token")
    return resp

@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})
