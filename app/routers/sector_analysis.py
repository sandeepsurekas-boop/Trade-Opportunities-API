from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional, List, Annotated
import time

from app.auth.auth import get_current_active_user, User
from app.services.data_collector import DataCollector
from app.services.market_analyzer import MarketAnalyzer

router = APIRouter()

# Initialize services
data_collector = DataCollector()
market_analyzer = MarketAnalyzer()

# Track analysis requests for rate limiting
analysis_requests = {}

@router.get("/analyze/{sector}", response_model=Dict[str, Any])
async def analyze_sector(
    sector: str,
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    """Analyze a specific sector and return market insights"""
    # Validate sector name
    sector = sector.lower().strip()
    if not sector or len(sector) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid sector name. Please provide a valid sector."
        )
    
    try:
        # Collect market data for the sector
        sector_data = await data_collector.get_sector_data(sector)
        
        # Analyze the data using Gemini API
        analysis_report = await market_analyzer.analyze_sector_data(sector_data)
        
        # Return the analysis report
        return {
            "sector": sector,
            "report": analysis_report,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "user": current_user.username
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing sector: {str(e)}"
        )

@router.get("/sectors", response_model=List[str])
async def get_available_sectors(
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    """Get a list of available sectors for analysis"""
    # Return a list of sectors that have mock data
    available_sectors = [
        "pharmaceuticals",
        "technology",
        "agriculture",
        "finance",
        "energy"
    ]
    
    return available_sectors