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
        
        news_text = "\n\n".join([f"- {article['title']} ({article['source']}, {article['date']}):\n  {article['summary']}" for article in news])
        
        prompt = f"""
        You are a financial analyst specializing in Indian markets. Analyze the {sector.upper()} sector and provide a structured report.
        
        Here's the data to analyze:
        
        MARKET DATA:
        {json.dumps(market_trends, indent=2)}
        
        RECENT NEWS:
        {news_text}
        
        INSTRUCTIONS:
        1. Analyze the provided data and generate a comprehensive sector report.
        2. Structure your analysis with clear headings and sections.
        3. Include both quantitative and qualitative analysis.
        4. Ensure all insights are data-driven and actionable.
        
        REQUIREMENTS:
        - Use markdown headings (## for sections)
        - Keep insights concise and focused
        - Include relevant statistics and metrics
        - Base all insights on the provided data
        - Organize information in a clear, readable format
        - Use bullet points for lists
        
        SUGGESTED SECTIONS:
        - Executive Summary
        - Market Overview
        - Key Performance Metrics
        - Recent Developments
        - Opportunities and Challenges
        - Investment Recommendations
        - Future Outlook
        
        Note: You can modify or add sections based on available data and insights.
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
            
            # Format the response with metadata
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
        ## Executive Summary
        The {sector} sector shows moderate growth with promising opportunities in the Indian market.
        
        ## Market Overview
        Current market conditions indicate stable performance with potential for expansion.
        
        ## Key Performance Metrics
        - Market Data: {market_trends}
        - Performance: Sector demonstrates resilience and growth potential
        
        ## Opportunities and Challenges
        
        ### Opportunities
        - Market expansion opportunities
        - Technology adoption and innovation
        - Strategic partnerships
        
        ### Challenges
        - Market volatility
        - Regulatory changes
        - Competitive pressures
        
        ## Investment Recommendations
        - Focus on companies with strong fundamentals
        - Monitor regulatory developments
        - Consider long-term growth potential
        
        ## Future Outlook
        The sector shows promise for sustained growth, supported by favorable market conditions and industry trends.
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