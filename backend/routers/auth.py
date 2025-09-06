from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from ..models.user import UserCreate, UserInDB, Token
from ..database.mongodb import get_database
from ..utils.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user
)
from datetime import timedelta
from ..config import settings
from bson import ObjectId

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")



@router.post("/register", response_model=Token)
async def register(user: UserCreate, db=Depends(get_database)):
    try:
        print(f"[DEBUG] Register request: {user}")
        # Check if user exists
        if db.users.find_one({"email": user.email}):
            print(f"[DEBUG] Email already registered: {user.email}")
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )
        # Create new user
        hashed_password = get_password_hash(user.password)
        user_dict = user.dict()
        user_dict["id"] = str(ObjectId())
        user_in_db = UserInDB(**user_dict, hashed_password=hashed_password)
        print(f"[DEBUG] Inserting user: {user_in_db.dict()}")
        db.users.insert_one(user_in_db.dict())
        # Create access token
        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )
        print(f"[DEBUG] Registration successful for {user.email}")
        return {"access_token": access_token, "token_type": "bearer"}
    except Exception as e:
        print(f"[ERROR] Registration failed: {e}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {e}")


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db=Depends(get_database)):
    print(f"[DEBUG] Login attempt: username={form_data.username}")
    user = db.users.find_one({"email": form_data.username})
    print(f"[DEBUG] User found: {user}")
    if not user or not verify_password(form_data.password, user.get("hashed_password", "")):
        print(f"[DEBUG] Login failed for {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": form_data.username},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
    )
    print(f"[DEBUG] Login successful for {form_data.username}")
    return {"access_token": access_token, "token_type": "bearer"}
