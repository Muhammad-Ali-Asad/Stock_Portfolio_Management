from fastapi import APIRouter, Depends, HTTPException
from ..models.user_profile import UserProfile
from ..models.user import User
from ..database.mongodb import get_database
from ..utils.auth import get_current_user

router = APIRouter()

@router.post("/setup", response_model=UserProfile)
async def setup_profile(
    profile: UserProfile,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    print(f"[DEBUG] setup_profile: current_user.id={current_user.id}")
    profile_dict = profile.dict()
    profile_dict["user_id"] = current_user.id
    
    # Update if exists, insert if not
    result = db.portfolios.update_one(
        {"user_id": current_user.id},
        {"$set": profile_dict},
        upsert=True
    )
    return profile_dict

@router.get("/", response_model=UserProfile)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    profile = db.portfolios.find_one({"user_id": current_user.id})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile
