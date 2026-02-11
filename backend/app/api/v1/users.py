from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import RequireAuth, get_db
from app.core.logging import get_logger
from app.schemas.user import UserPreferences, UserResponse, UserUpdate
from app.services.user_service import UserService

logger = get_logger(__name__)
router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get current user profile"""
    user_service = UserService(db)
    user = await user_service.get_by_id(current_user["id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/me", response_model=UserResponse)
async def update_me(
    update_data: UserUpdate,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Update current user profile"""
    user_service = UserService(db)
    user = await user_service.update(current_user["id"], update_data)
    logger.info("User updated", user_id=current_user["id"])
    return user


@router.put("/me/preferences", response_model=UserResponse)
async def update_preferences(
    preferences: UserPreferences,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Update user travel preferences"""
    user_service = UserService(db)
    user = await user_service.update_preferences(current_user["id"], preferences)
    logger.info("Preferences updated", user_id=current_user["id"])
    return user


@router.get("/me/stats")
async def get_user_stats(
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get user travel statistics"""
    user_service = UserService(db)
    stats = await user_service.get_travel_stats(current_user["id"])
    return stats


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Delete user account"""
    user_service = UserService(db)
    await user_service.delete(current_user["id"])
    logger.info("User deleted", user_id=current_user["id"])
    return None