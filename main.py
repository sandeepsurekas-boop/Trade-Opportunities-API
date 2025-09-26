import uvicorn
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from app.routers import sector_analysis
from app.auth import auth
from app.middleware.rate_limiter import RateLimitMiddleware

app = FastAPI(
    title="Trade Opportunities API",
    description="API for analyzing market data and providing trade opportunities for specific sectors in India",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Include routers
app.include_router(auth.router, tags=["Authentication"])
app.include_router(sector_analysis.router, tags=["Sector Analysis"])

@app.get("/", tags=["Root"])
async def root():
    return {"message": "Welcome to the Trade Opportunities API"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)