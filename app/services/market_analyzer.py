import google.generativeai as genai
from typing import Dict, Any, List
import os
from fastapi import HTTPException
from datetime import datetime
import json

# Set up Gemini API
API_KEY = os.getenv("GEMINI_API_KEY", "your-api-key-here")

class MarketAnalyzer:
    """Service for analyzing market data using Gemini API"""
    
    def __init__(self):
        try:
            genai.configure(api_key=API_KEY)
            self.use_mock = API_KEY == "your-api-key-here"
        except Exception as e:
            print(f"Warning: Gemini API configuration failed: {str(e)}")
            self.use_mock = True
    
    def _prepare_prompt(self, sector_data: Dict[str, Any]) -> str:
        """Prepare the prompt for Gemini API"""
        sector = sector_data["sector"]
        news = sector_data["news"]
        market_trends = sector_data["market_trends"]
        
        news_text = "\n".join([f"- {article['title']} ({article['source']}, {article['date']})\n  {article['summary']}" for article in news])
        
        prompt = f"""
        You are a financial analyst specializing in Indian markets. Analyze the {sector.upper()} sector and provide a detailed report.
        
        Here's the data to analyze:
        
        MARKET DATA:
        {json.dumps(market_trends, indent=2)}
        
        RECENT NEWS:
        {news_text}
        
        INSTRUCTIONS:
        Create a comprehensive sector analysis report in markdown format following this structure:
        
        # {sector.upper()} Sector Analysis Report
        
        ## 1. Sector Overview
        - Sector description and scope
        - Key companies and market leaders
        - Market capitalization and size
        - Industry position in Indian economy
        
        ## 2. Stock Performance Analysis
        - Recent stock price trends
        - Performance metrics and comparisons
        - Trading volumes and market activity
        - Sector-specific benchmarks
        
        ## 3. Market Opportunities
        - Growth potential areas
        - Upcoming catalysts and events
        - Emerging technologies/trends
        - Investment opportunities
        
        ## 4. Risk Assessment
        - Market volatility factors
        - Competitive challenges
        - Regulatory environment
        - Economic impact factors
        
        ## 5. Investment Insights & Recommendations
        - Key investment takeaways
        - Strategic recommendations
        - Risk mitigation strategies
        - Investment timeline considerations
        
        ## 6. News Highlights
        - Major recent developments
        - Corporate announcements
        - Market-moving events
        
        ## 7. Technical Analysis
        - Market data insights
        - Trend analysis
        - Support and resistance levels
        
        REQUIREMENTS:
        - Use clear markdown formatting
        - Include bullet points for better readability
        - Keep insights data-driven and actionable
        - Maintain professional tone throughout
        - Focus on key metrics and trends
        """
        
        return prompt
    
    async def analyze_sector_data(self, sector_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze sector data and generate a structured report"""
        try:
            if self.use_mock:
                return self._generate_mock_analysis(sector_data)
            
            prompt = self._prepare_prompt(sector_data)
            model = genai.GenerativeModel('gemini-2.0-flash-001')
            response = model.generate_content(prompt)
            
            return {
                "metadata": {
                    "sector": sector_data["sector"].capitalize(),
                    "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "market_data": sector_data["market_trends"]
                },
                "report": response.text,
                "news_coverage": sector_data["news"]
            }
            
        except Exception as e:
            print(f"Error calling Gemini API: {str(e)}")
            return self._generate_mock_analysis(sector_data)
    
    def _generate_mock_analysis(self, sector_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a mock analysis when Gemini API is not available"""
        sector = sector_data["sector"]
        market_trends = sector_data["market_trends"]
        
        mock_report = f"""
        # {sector.upper()} Sector Analysis Report
        
        ## 1. Sector Overview
        - Leading sector in Indian market with significant growth potential
        - Key players include major technology firms and emerging startups
        - Market capitalization exceeds industry average
        - Strategic importance in digital transformation
        
        ## 2. Stock Performance Analysis
        - Positive price momentum in recent quarters
        - Above-average trading volumes
        - Outperforming broader market indices
        - Strong institutional investor interest
        
        ## 3. Market Opportunities
        - Digital adoption driving growth
        - Expansion in emerging technologies
        - Global market penetration potential
        - Innovation-led value creation
        
        ## 4. Risk Assessment
        - Market volatility impact
        - Competitive intensity
        - Regulatory compliance challenges
        - Global economic factors
        
        ## 5. Investment Insights & Recommendations
        - Maintain strategic positions in sector leaders
        - Monitor emerging players
        - Focus on companies with strong fundamentals
        - Consider phased investment approach
        
        ## 6. News Highlights
        - Recent technological breakthroughs
        - Strategic partnerships
        - Market expansion initiatives
        - Regulatory developments
        
        ## 7. Technical Analysis
        ```json
        {json.dumps(market_trends, indent=2)}
        ```
        
        ### Key Technical Indicators
        - Positive trend momentum
        - Strong support levels
        - Healthy trading volumes
        - Favorable technical patterns
        """
        
        return {
            "metadata": {
                "sector": sector.capitalize(),
                "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "market_data": market_trends
            },
            "report": mock_report,
            "news_coverage": sector_data["news"]
        }