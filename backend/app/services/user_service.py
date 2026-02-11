from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserPreferences, UserUpdate
from app.services.base import BaseService


class UserService(BaseService[User]):
    """User business logic"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()
    
    async def create(self, user_data: UserCreate) -> User:
        """Create new user"""
        user = User(
            email=user_data.email.lower(),
            hashed_password=get_password_hash(user_data.password),
            full_name=user_data.full_name,
            timezone=user_data.timezone,
            currency_preference=user_data.currency_preference
        )
        
        self.db.add(user)
        await self.commit()
        await self.refresh(user)
        
        return user
    
    async def update(self, user_id: UUID, update_data: UserUpdate) -> User:
        """Update user"""
        user = await self.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            if field == "preferences":
                # Merge preferences
                current_prefs = user.preferences or {}
                current_prefs.update(value)
                user.preferences = current_prefs
            else:
                setattr(user, field, value)
        
        await self.commit()
        await self.refresh(user)
        
        return user
    
    async def update_preferences(
        self,
        user_id: UUID,
        preferences: UserPreferences
    ) -> User:
        """Update user preferences"""
        user = await self.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        user.preferences = preferences.model_dump()
        await self.commit()
        await self.refresh(user)
        
        return user
    
    async def delete(self, user_id: UUID) -> None:
        """Delete user (soft delete)"""
        user = await self.get_by_id(user_id)
        if user:
            user.is_active = False
            await self.commit()
    
    async def get_travel_stats(self, user_id: UUID) -> dict:
        """Get user travel statistics"""
        # Would aggregate from trips
        return {
            "total_trips": 0,
            "total_countries": 0,
            "total_days_traveled": 0,
            "favorite_destinations": [],
            "travel_style_evolution": []
        }
    
    async def update_behavior_profile(
        self,
        user_id: UUID,
        interaction_data: dict
    ) -> None:
        """Update behavioral profile based on interactions"""
        user = await self.get_by_id(user_id)
        if not user:
            return
        
        # Update behavior profile based on interaction
        # This would use ML to update preferences
        pass