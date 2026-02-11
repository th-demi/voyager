from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import OptionalAuth, get_db
from app.core.logging import get_logger
from app.schemas.destination import ActivityResponse, DestinationResponse, DestinationSearch
from app.schemas.common import PaginatedResponse
from app.services.rag_service import rag_service

logger = get_logger(__name__)
router = APIRouter()


@router.get("/search")
async def search_destinations(
    q: str = Query(..., min_length=2),
    season: Optional[str] = None,
    budget: Optional[str] = None,
    styles: List[str] = Query(default=[]),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    current_user: Optional[dict] = Depends(OptionalAuth),
    db: AsyncSession = Depends(get_db)
):
    """Semantic search for destinations using RAG"""
    results = await rag_service.search_destinations(
        query=q,
        filters={
            "season": season,
            "budget": budget,
            "styles": styles
        },
        page=page,
        page_size=page_size
    )
    
    return PaginatedResponse.create(
        items=results,
        total=len(results),  # Would be actual count from DB
        page=page,
        page_size=page_size
    )


@router.get("/autocomplete")
async def autocomplete_destinations(
    q: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=20)
):
    """Autocomplete destination names"""
    # Would query database for matching names
    suggestions = await rag_service.autocomplete(q, limit)
    return suggestions


@router.get("/{destination_id}", response_model=DestinationResponse)
async def get_destination(
    destination_id: str,
    current_user: Optional[dict] = Depends(OptionalAuth)
):
    """Get destination details"""
    destination = await rag_service.get_destination(destination_id)
    return destination


@router.get("/{destination_id}/activities")
async def get_activities(
    destination_id: str,
    category: Optional[str] = None,
    indoor_outdoor: Optional[str] = None,
    price_level: Optional[int] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    current_user: Optional[dict] = Depends(OptionalAuth)
):
    """Get activities for destination"""
    activities = await rag_service.get_activities(
        destination_id=destination_id,
        filters={
            "category": category,
            "indoor_outdoor": indoor_outdoor,
            "price_level": price_level
        },
        page=page,
        page_size=page_size
    )
    
    return PaginatedResponse.create(
        items=activities,
        total=len(activities),
        page=page,
        page_size=page_size
    )


@router.get("/{destination_id}/insights")
async def get_ai_insights(
    destination_id: str,
    current_user: Optional[dict] = Depends(OptionalAuth)
):
    """Get AI-generated insights about destination"""
    insights = await rag_service.generate_destination_insights(
        destination_id=destination_id,
        user_preferences=current_user.get("preferences") if current_user else None
    )
    
    return {
        "insights": insights,
        "highlights": [],
        "local_tips": [],
        "safety_info": {}
    }


@router.get("/{destination_id}/weather")
async def get_destination_weather(
    destination_id: str,
    days: int = Query(7, ge=1, le=14)
):
    """Get weather forecast for destination"""
    from app.mcp.client import mcp_client
    
    weather = await mcp_client.get_weather_forecast(destination_id, days)
    return weather


@router.post("/{destination_id}/ingest")
async def ingest_destination_content(
    destination_id: str,
    content: dict,
    current_user: dict = Depends(OptionalAuth)
):
    """Ingest content for RAG (admin only)"""
    # Would check admin permissions
    chunks = await rag_service.ingest_destination_content(
        destination_id=destination_id,
        content=content.get("text"),
        metadata=content.get("metadata", {})
    )
    
    return {"ingested_chunks": chunks}