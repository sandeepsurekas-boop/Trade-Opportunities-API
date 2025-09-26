import requests
from typing import Dict, List, Any, Optional
import json
import time
from fastapi import HTTPException
import aiohttp
from datetime import datetime, timedelta
import os
from app.utils.config import settings

class DataCollector:
    """Service for collecting market data from various sources"""
    
    def __init__(self):
        # Cache to store results and reduce API calls
        self.cache: Dict[str, Dict[str, Any]] = {}
        # Cache expiry time in seconds (1 hour)
        self.cache_expiry = settings.CACHE_EXPIRY
        # News API configuration
        self.news_api_key = settings.NEWS_API_KEY
        self.news_api_url = "https://newsapi.org/v2/everything"
        # Market data API configuration
        self.market_data_api_url = "https://www.alphavantage.co/query"
        self.alpha_vantage_key = settings.ALPHA_VANTAGE_KEY
    
    async def collect_sector_data(self, sector: str) -> Dict[str, Any]:
        """Collect all relevant data for a sector"""
        try:
            # Get news data
            news_data = await self._get_news_data(sector)
            
            # Get market data
            market_data = await self._get_market_data(sector)
            
            return {
                "sector": sector,
                "news": news_data,
                "market_trends": market_data
            }
            
        except Exception as e:
            print(f"Error collecting sector data: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error collecting sector data: {str(e)}")
    
    async def _get_news_data(self, sector: str) -> List[Dict[str, str]]:
        """Get real news articles related to the sector using NewsAPI"""
        
        if not self.news_api_key:
            # Fallback to mock data if API key is not configured
            return self._get_fallback_news(sector)
        
        try:
            # Calculate date range (last 30 days)
            from_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            
            async with aiohttp.ClientSession() as session:
                params = {
                    "q": f"{sector} sector India market",
                    "from": from_date,
                    "sortBy": "publishedAt",
                    "language": "en",
                    "apiKey": self.news_api_key
                }
                
                async with session.get(self.news_api_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        articles = data.get("articles", [])
                        
                        # Transform API response to our format
                        processed_articles = []
                        for article in articles[:5]:  # Limit to 5 articles
                            processed_articles.append({
                                "title": article.get("title", "No title"),
                                "source": article.get("source", {}).get("name", "Unknown"),
                                "date": article.get("publishedAt", "")[:10],  # Extract date part
                                "summary": article.get("description", "No description available")
                            })
                        
                        return processed_articles if processed_articles else self._get_fallback_news(sector)
                    else:
                        # API call failed, fallback to mock data
                        return self._get_fallback_news(sector)
                        
        except Exception as e:
            print(f"News API error: {e}")
            return self._get_fallback_news(sector)
    
    async def _get_market_data(self, sector: str) -> Dict[str, Any]:
        """Get real market data for the sector using Alpha Vantage API"""
        
        if not self.alpha_vantage_key:
            # Fallback to mock data if API key is not configured
            return self._get_fallback_market_data(sector)
        
        try:
            # Map sectors to stock symbols for market data lookup
            sector_symbols = {
                "pharmaceuticals": "NSE:NIFTY_PHARMA",
                "technology": "NSE:NIFTY_IT",
                "finance": "NSE:NIFTY_BANK",
                "energy": "NSE:NIFTY_ENERGY",
                "automobile": "NSE:NIFTY_AUTO"
            }
            
            symbol = sector_symbols.get(sector.lower())
            if not symbol:
                return self._get_fallback_market_data(sector)
            
            async with aiohttp.ClientSession() as session:
                # Get sector performance data
                params = {
                    "function": "TIME_SERIES_DAILY",
                    "symbol": symbol,
                    "apikey": self.alpha_vantage_key,
                    "outputsize": "compact"
                }
                
                async with session.get(self.market_data_api_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Extract latest price data
                        time_series = data.get("Time Series (Daily)", {})
                        if time_series:
                            latest_date = list(time_series.keys())[0]
                            latest_data = time_series[latest_date]
                            
                            # Calculate performance metrics
                            previous_date = list(time_series.keys())[1]
                            previous_data = time_series[previous_date]
                            
                            current_price = float(latest_data["4. close"])
                            previous_price = float(previous_data["4. close"])
                            price_change = current_price - previous_price
                            price_change_percent = (price_change / previous_price) * 100
                            
                            return {
                                "current_price": f"₹{current_price:.2f}",
                                "price_change": f"₹{price_change:.2f}",
                                "price_change_percent": f"{price_change_percent:.2f}%",
                                "volume": latest_data["5. volume"],
                                "last_updated": latest_date,
                                "symbol": symbol
                            }
                        
            # If API call fails or no data, fallback to mock
            return self._get_fallback_market_data(sector)
                        
        except Exception as e:
            print(f"Market data API error: {e}")
            return self._get_fallback_market_data(sector)
    
    def _get_fallback_news(self, sector: str) -> List[Dict[str, str]]:
        """Get mock news data for a sector"""
        # Mock news data for different sectors
        news_data = {
            "pharmaceuticals": [
                {
                    "title": "Indian Pharma Exports Surge 8% in Q2 2023",
                    "source": "Economic Times",
                    "date": "2023-10-15",
                    "summary": "Indian pharmaceutical exports have shown robust growth of 8% in the second quarter of 2023, driven by increased demand from North America and emerging markets."
                },
                {
                    "title": "Government Approves New Pharma Policy to Boost Domestic Production",
                    "source": "Business Standard",
                    "date": "2023-09-28",
                    "summary": "The Indian government has approved a new pharmaceutical policy aimed at reducing import dependence and boosting domestic production of active pharmaceutical ingredients."
                },
                {
                    "title": "Major Indian Pharma Companies Expanding R&D Facilities",
                    "source": "Mint",
                    "date": "2023-10-05",
                    "summary": "Leading Indian pharmaceutical companies are significantly expanding their research and development facilities, with investments totaling over $500 million announced in the past quarter."
                }
            ],
            "technology": [
                {
                    "title": "Indian IT Services Growth Slows Amid Global Economic Concerns",
                    "source": "Economic Times",
                    "date": "2023-10-12",
                    "summary": "Growth in India's IT services sector has moderated to 6-8% in the latest quarter, down from double-digit growth last year, as global clients exercise caution amid economic uncertainty."
                },
                {
                    "title": "Indian Tech Startups Secure $2.5 Billion in Funding Despite Global Slowdown",
                    "source": "TechCrunch",
                    "date": "2023-10-02",
                    "summary": "Indian technology startups have secured $2.5 billion in funding in Q3 2023, showing resilience despite the global funding winter affecting tech investments worldwide."
                },
                {
                    "title": "Government Launches $1 Billion Fund for Deep Tech Innovation",
                    "source": "Business Standard",
                    "date": "2023-09-20",
                    "summary": "The Indian government has launched a $1 billion fund to support deep tech innovation in areas such as artificial intelligence, quantum computing, and semiconductor design."
                }
            ],
            "agriculture": [
                {
                    "title": "Monsoon Variability Impacts Kharif Crop Output",
                    "source": "The Hindu",
                    "date": "2023-10-10",
                    "summary": "Irregular monsoon patterns have led to mixed results for kharif crop production, with some regions reporting bumper harvests while others face shortfalls."
                },
                {
                    "title": "Agricultural Exports Hit Record $50 Billion",
                    "source": "Economic Times",
                    "date": "2023-09-25",
                    "summary": "India's agricultural exports have reached a record $50 billion in the fiscal year 2022-23, with significant contributions from rice, spices, and horticultural products."
                },
                {
                    "title": "New Agritech Startups Transforming Farm Productivity",
                    "source": "Mint",
                    "date": "2023-10-08",
                    "summary": "A new wave of agritech startups is helping Indian farmers increase productivity by 15-30% through precision farming technologies, IoT solutions, and AI-driven advisory services."
                }
            ],
            "finance": [
                {
                    "title": "RBI Holds Rates Steady Amid Inflation Concerns",
                    "source": "Economic Times",
                    "date": "2023-10-06",
                    "summary": "The Reserve Bank of India has maintained key interest rates in its latest monetary policy meeting, citing persistent inflation concerns despite moderating headline numbers."
                },
                {
                    "title": "Digital Lending Platforms See 40% Growth in Rural India",
                    "source": "Financial Express",
                    "date": "2023-09-30",
                    "summary": "Digital lending platforms are reporting 40% year-on-year growth in rural India, as financial inclusion initiatives and smartphone penetration drive adoption of formal credit channels."
                },
                {
                    "title": "Indian Banks' Asset Quality Improves, NPAs at 5-Year Low",
                    "source": "Business Standard",
                    "date": "2023-10-14",
                    "summary": "Indian banks have reported a significant improvement in asset quality, with non-performing assets (NPAs) reaching a five-year low of 4.5% for the banking sector as a whole."
                }
            ],
            "energy": [
                {
                    "title": "India Adds 15 GW of Renewable Energy Capacity in 2023",
                    "source": "Economic Times",
                    "date": "2023-10-11",
                    "summary": "India has added 15 GW of renewable energy capacity in 2023 so far, putting it on track to meet its ambitious target of 500 GW of non-fossil fuel capacity by 2030."
                },
                {
                    "title": "Oil PSUs Announce $20 Billion Investment in Green Hydrogen",
                    "source": "Business Standard",
                    "date": "2023-09-22",
                    "summary": "India's public sector oil companies have collectively announced investments worth $20 billion in green hydrogen production and infrastructure over the next decade."
                },
                {
                    "title": "Power Demand Hits New Peak, Straining Distribution Infrastructure",
                    "source": "The Hindu",
                    "date": "2023-10-03",
                    "summary": "India's power demand reached a new all-time high in September, putting strain on distribution infrastructure and highlighting the need for grid modernization investments."
                }
            ]
        }
        
        # Return news for the requested sector or empty list if not found
        return news_data.get(sector.lower(), [
            {
                "title": f"No specific news found for {sector} sector",
                "source": "System",
                "date": time.strftime("%Y-%m-%d"),
                "summary": f"We couldn't find specific news articles for the {sector} sector. Please try a different sector such as pharmaceuticals, technology, agriculture, finance, or energy."
            }
        ])
    
    def _get_fallback_market_data(self, sector: str) -> Dict[str, Any]:
        """Get mock market data for a sector"""
        # Mock market data for different sectors
        market_data = {
            "pharmaceuticals": {
                "market_cap": "$85 billion",
                "growth_rate": "8.5%",
                "key_players": ["Sun Pharma", "Dr. Reddy's", "Cipla", "Aurobindo Pharma", "Lupin"],
                "export_contribution": "$25 billion",
                "trends": [
                    "Increasing focus on specialty and complex generics",
                    "Growing investment in biosimilars",
                    "Expansion in emerging markets",
                    "Rising R&D expenditure",
                    "Consolidation through mergers and acquisitions"
                ],
                "challenges": [
                    "Regulatory scrutiny in developed markets",
                    "Price erosion in generic segments",
                    "Rising competition from China and other markets",
                    "Supply chain vulnerabilities exposed by pandemic"
                ],
                "opportunities": [
                    "Contract manufacturing for global pharma companies",
                    "Expansion of vaccine manufacturing capabilities",
                    "Development of complex generics and biosimilars",
                    "Digital transformation in clinical trials and manufacturing",
                    "Government PLI scheme incentives"
                ]
            },
            "technology": {
                "market_cap": "$250 billion",
                "growth_rate": "7.2%",
                "key_players": ["TCS", "Infosys", "HCL Technologies", "Wipro", "Tech Mahindra"],
                "export_contribution": "$150 billion",
                "trends": [
                    "Accelerated cloud adoption across industries",
                    "Growing demand for AI and machine learning solutions",
                    "Expansion of GCCs (Global Capability Centers) in India",
                    "Increasing focus on cybersecurity services",
                    "Rise of hybrid work models driving digital transformation"
                ],
                "challenges": [
                    "Talent shortage in emerging technologies",
                    "Margin pressure due to rising wages",
                    "Slowdown in discretionary IT spending by global clients",
                    "Geopolitical tensions affecting global delivery model"
                ],
                "opportunities": [
                    "Digital transformation projects across industries",
                    "Growth in engineering R&D services",
                    "Expansion in healthcare and fintech solutions",
                    "Development of India-specific technology solutions",
                    "Government digitization initiatives"
                ]
            },
            "agriculture": {
                "market_cap": "$375 billion",
                "growth_rate": "4.1%",
                "key_players": ["ITC Agri", "Godrej Agrovet", "Coromandel International", "UPL", "Kaveri Seeds"],
                "export_contribution": "$50 billion",
                "trends": [
                    "Adoption of precision farming technologies",
                    "Growth in organic and natural farming",
                    "Increasing contract farming arrangements",
                    "Rise of farmer producer organizations (FPOs)",
                    "Integration of supply chains through digital platforms"
                ],
                "challenges": [
                    "Climate change and weather variability",
                    "Fragmented landholdings affecting scale efficiency",
                    "Water scarcity in major agricultural regions",
                    "Post-harvest losses due to inadequate infrastructure"
                ],
                "opportunities": [
                    "Agritech solutions for smallholder farmers",
                    "Export markets for organic and specialty produce",
                    "Food processing and value addition",
                    "Sustainable agriculture practices and certification",
                    "Cold chain and logistics infrastructure development"
                ]
            },
            "finance": {
                "market_cap": "$420 billion",
                "growth_rate": "9.8%",
                "key_players": ["HDFC Bank", "SBI", "ICICI Bank", "Axis Bank", "Kotak Mahindra Bank"],
                "asset_under_management": "$1.2 trillion",
                "trends": [
                    "Rapid digitization of financial services",
                    "Growth in UPI and digital payment ecosystem",
                    "Expansion of fintech partnerships with traditional banks",
                    "Increasing focus on financial inclusion",
                    "Rise of neobanking and specialized lending platforms"
                ],
                "challenges": [
                    "Asset quality concerns in certain sectors",
                    "Regulatory changes and compliance costs",
                    "Competition from fintech disruptors",
                    "Cybersecurity and data privacy risks"
                ],
                "opportunities": [
                    "Underbanked population segments",
                    "Wealth management for growing middle class",
                    "MSME lending and supply chain financing",
                    "Green finance and sustainable investing",
                    "Cross-selling of insurance and investment products"
                ]
            },
            "energy": {
                "market_cap": "$310 billion",
                "growth_rate": "6.5%",
                "key_players": ["Reliance Industries", "NTPC", "Adani Green", "ONGC", "Tata Power"],
                "installed_capacity": "400 GW",
                "trends": [
                    "Rapid expansion of renewable energy capacity",
                    "Transition from coal to cleaner energy sources",
                    "Development of green hydrogen ecosystem",
                    "Modernization of transmission and distribution infrastructure",
                    "Growth in electric vehicle charging infrastructure"
                ],
                "challenges": [
                    "Integration of intermittent renewable energy",
                    "Financial health of distribution companies",
                    "Land acquisition for large-scale projects",
                    "Balancing energy security with transition goals"
                ],
                "opportunities": [
                    "Renewable energy project development",
                    "Energy storage solutions and technologies",
                    "Smart grid and metering infrastructure",
                    "Green hydrogen production and applications",
                    "Decentralized energy solutions for rural areas"
                ]
            }
        }
        
        # Return market data for the requested sector or default data if not found
        return market_data.get(sector.lower(), {
            "market_cap": "Not available",
            "growth_rate": "Not available",
            "key_players": ["Not available"],
            "trends": [f"No specific market data found for {sector} sector"],
            "challenges": ["Not available"],
            "opportunities": ["Not available"]
        })
    
    async def get_available_sectors(self) -> List[str]:
        """Get a list of available sectors for analysis"""
        try:
            sectors = ["pharmaceuticals", "technology", "finance", "energy", "automobile", "agriculture"]
            return sorted(sectors)
        except Exception as e:
            print(f"Error getting available sectors: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error getting available sectors: {str(e)}")