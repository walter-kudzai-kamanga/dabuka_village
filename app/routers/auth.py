from fastapi import APIRouter
from fastapi import APIRouter, Depends
from app.core.auth import get_current_user
router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/login")
def login():
    return {
        "message": "Login endpoint (JWT logic will go here)"
    }

@router.get("/me")
def read_current_user(current_user=Depends(get_current_user)):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "community_id": current_user.community_id
    }