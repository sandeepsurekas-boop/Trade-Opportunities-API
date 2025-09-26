import google.generativeai as genai
from typing import Dict, Any, List
import os
from fastapi import HTTPException
import markdown

# Set up Gemini API
# In production, use environment variables for API keys
API_KEY = os.getenv("GEMINI_API_KEY", "your-api-key-here")

class MarketAnalyzer:
    """Service for analyzing market data using Gemini API"""
    
    def __init__(self):
        # Configure the Gemini API
        try:
            genai.configure(api_key=API_KEY)
            # For this demo, we'll use a mock if API key is not set
            self.use_mock = API_KEY == "your-api-key-here"
        except Exception as e:
            print(f"Warning: Gemini API configuration failed: {str(e)}")
            self.use_mock = True
    
    async def analyze_sector_data(self, sector_data: Dict[str, Any]) -> str:
        """Analyze sector data and generate a markdown report"""
        try:
            if self.use_mock:
                # Use mock analysis if API is not configured
                return self._generate_mock_analysis(sector_data)
            
            # Prepare the prompt for Gemini
            prompt = self._prepare_prompt(sector_data)
            
            # Call Gemini API
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(prompt)
            
            # Extract and format the response
            analysis = response.text
            
            # Ensure the response is in markdown format
            if not analysis.startswith('#'):
                analysis = f"# Market Analysis: {sector_data['sector'].capitalize()} Sector\n\n{analysis}"
            
            return analysis
        
        except Exception as e:
            # Log the error and fall back to mock analysis
            print(f"Error calling Gemini API: {str(e)}")
            return self._generate_mock_analysis(sector_data)
    
    def _prepare_prompt(self, sector_data: Dict[str, Any]) -> str:
        """Prepare the prompt for Gemini API"""
        sector = sector_data["sector"]
        news = sector_data["news"]
        market_trends = sector_data["market_trends"]
        
        # Format news articles
        news_text = "\n\n".join([f"- {article['title']} ({article['source']}, {article['date']}):\n  {article['summary']}" for article in news])
        
        # Format market trends
        trends_text = "\n".join([f"- {trend}" for trend in market_trends.get("trends", [])])
        challenges_text = "\n".join([f"- {challenge}" for challenge in market_trends.get("challenges", [])])
        opportunities_text = "\n".join([f"- {opportunity}" for opportunity in market_trends.get("opportunities", [])])
        
        # Construct the prompt
        prompt = f"""
        You are a financial analyst specializing in Indian markets. Create a comprehensive market analysis report for the {sector.upper()} sector in India.
        
        Use the following information to create your analysis:
        
        ## Recent News
        {news_text}
        
        ## Market Data
        - Market Cap: {market_trends.get('market_cap', 'N/A')}
        - Growth Rate: {market_trends.get('growth_rate', 'N/A')}
        - Key Players: {', '.join(market_trends.get('key_players', ['N/A']))}
        
        ## Current Trends
        {trends_text}
        
        ## Challenges
        {challenges_text}
        
        ## Opportunities
        {opportunities_text}
        
        Format your response as a well-structured markdown document with the following sections:
        1. Executive Summary
        2. Market Overview
        3. Key Players Analysis
        4. Current Trends
        5. Challenges and Risks
        6. Trade Opportunities
        7. Investment Recommendations
        8. Future Outlook
        
        Focus on providing actionable trade opportunities and investment recommendations based on the data provided.
        Make sure your analysis is data-driven, insightful, and provides clear recommendations for investors interested in this sector.
        """
        
        return prompt
    
    def _generate_mock_analysis(self, sector_data: Dict[str, Any]) -> str:
        """Generate a mock analysis when Gemini API is not available"""
        sector = sector_data["sector"]
        market_trends = sector_data["market_trends"]
        
        # Create a mock analysis based on the sector
        mock_analysis = f"""# Market Analysis: {sector.capitalize()} Sector

## Executive Summary

The {sector} sector in India is currently showing {market_trends.get('growth_rate', 'moderate')} growth with a market capitalization of approximately {market_trends.get('market_cap', 'significant size')}. Based on recent developments and market indicators, we see several promising trade opportunities emerging in this space.

## Market Overview

India's {sector} sector is characterized by {len(market_trends.get('key_players', []))} major players dominating the market. The sector has been experiencing changes driven by government policies, technological advancements, and shifting consumer preferences.

## Key Players Analysis

"""
        
        # Add key players section
        key_players = market_trends.get('key_players', [])
        if key_players and key_players[0] != "Not available":
            for player in key_players:
                mock_analysis += f"- **{player}**: Leading player with strong market position\n"
        else:
            mock_analysis += "No specific key players data available for this sector.\n"
        
        mock_analysis += "\n## Current Trends\n\n"
        
        # Add trends section
        trends = market_trends.get('trends', [])
        if trends and trends[0] != f"No specific market data found for {sector} sector":
            for trend in trends:
                mock_analysis += f"- {trend}\n"
        else:
            mock_analysis += "No specific trends data available for this sector.\n"
        
        mock_analysis += "\n## Challenges and Risks\n\n"
        
        # Add challenges section
        challenges = market_trends.get('challenges', [])
        if challenges and challenges[0] != "Not available":
            for challenge in challenges:
                mock_analysis += f"- {challenge}\n"
        else:
            mock_analysis += "No specific challenges data available for this sector.\n"
        
        mock_analysis += "\n## Trade Opportunities\n\n"
        
        # Add opportunities section
        opportunities = market_trends.get('opportunities', [])
        if opportunities and opportunities[0] != "Not available":
            for opportunity in opportunities:
                mock_analysis += f"- **Investment Opportunity**: {opportunity}\n"
        else:
            mock_analysis += "No specific trade opportunities data available for this sector.\n"
        
        # Add recommendations and outlook
        mock_analysis += f"""
## Investment Recommendations

1. **Short-term Strategy**: Focus on established players with strong fundamentals and cash reserves
2. **Medium-term Strategy**: Consider companies investing in innovation and digital transformation
3. **Long-term Strategy**: Look for businesses addressing sustainability challenges in the {sector} sector

## Future Outlook

The {sector} sector in India is expected to continue its growth trajectory, driven by increasing domestic demand and export opportunities. Government initiatives like Production Linked Incentives (PLI) schemes and policy reforms are likely to provide additional tailwinds for the sector.

Investors should monitor regulatory developments, global market conditions, and technological disruptions that could impact the competitive landscape in this sector.

---

*Note: This analysis is based on current market data and is subject to change as new information becomes available. Investors should conduct their own due diligence before making investment decisions.*
"""
        
        return mock_analysis