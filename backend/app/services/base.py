from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")


class BaseService(Generic[ModelType]):
    """Base service class with common CRUD operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def commit(self):
        """Commit current transaction"""
        await self.db.commit()
    
    async def refresh(self, obj: ModelType):
        """Refresh object from database"""
        await self.db.refresh(obj)
    
    async def flush(self):
        """Flush pending changes"""
        await self.db.flush()