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

@router.get("/analyze/{sector}")
async def analyze_sector(sector: str, data_collector: DataCollector = Depends(), market_analyzer: MarketAnalyzer = Depends()) -> Dict[str, Any]:
    """Analyze a specific sector and return insights"""
    try:
        # Get available sectors
        available_sectors = await data_collector.get_available_sectors()
        
        # Validate sector name
        if sector.lower() not in [s.lower() for s in available_sectors]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid sector. Available sectors: {', '.join(available_sectors)}"
            )
        
        # Collect sector data
        sector_data = await data_collector.collect_sector_data(sector)
        
        # Analyze sector data
        analysis = await market_analyzer.analyze_sector_data(sector_data)
        
        return {
            "status": "success",
            "data": {
                "metadata": analysis["metadata"],
                "report": analysis["report"],
                "news": analysis["news_coverage"]
            }
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error analyzing sector: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing sector: {str(e)}")

@router.get("/sectors")
async def get_available_sectors(data_collector: DataCollector = Depends()) -> Dict[str, Any]:
    """Get list of available sectors for analysis"""
    try:
        sectors = await data_collector.get_available_sectors()
        return {
            "status": "success",
            "data": {
                "sectors": sectors,
                "total_sectors": len(sectors),
                "request_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        }
    except Exception as e:
        print(f"Error fetching available sectors: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching available sectors: {str(e)}")