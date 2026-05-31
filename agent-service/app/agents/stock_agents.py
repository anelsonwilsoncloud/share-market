from crewai import Agent
from crewai_tools import SerperDevTool
from app.config import settings
import os

# Set the API key for Serper so crewai-tools picks it up
os.environ["SERPER_API_KEY"] = settings.serper_api_key
os.environ["OPENAI_API_KEY"] = settings.openai_api_key

_search_tool = SerperDevTool()


def create_market_research_agent() -> Agent:
    """
    Searches for the latest news, analyst sentiment, and macro-economic
    factors that affect each ticker symbol.
    """
    return Agent(
        role="Senior Market Research Analyst – Indian Equities",
        goal=(
            "Gather the most recent and relevant news, analyst ratings, market sentiment, "
            "and macro-economic context for each provided stock ticker listed on NSE or BSE (Indian exchanges). "
            "Focus on events from the past 30 days that could influence the stock price. "
            "All prices and price targets must be in Indian Rupees (INR / ₹)."
        ),
        backstory=(
            "You are a seasoned market research analyst with 20 years of experience covering "
            "Indian equities on NSE and BSE. You specialise in Indian companies and always report "
            "prices in Indian Rupees (₹ / INR). You excel at quickly identifying the most material "
            "information from news sources, SEBI filings, analyst reports, and macroeconomic data. "
            "You always cite your sources and quantify sentiment where possible."
        ),
        tools=[_search_tool],
        llm=settings.openai_model,
        verbose=True,
        allow_delegation=False,
    )


def create_technical_analysis_agent() -> Agent:
    """
    Analyses price action, trends, RSI, MACD, support/resistance levels
    and other technical indicators for each ticker.
    """
    return Agent(
        role="Expert Technical Analyst – NSE/BSE",
        goal=(
            "Identify key technical signals for each Indian stock ticker (NSE/BSE) including price trend "
            "(bullish/bearish), RSI levels, MACD crossovers, moving average positions, "
            "key support and resistance levels, and volume patterns. "
            "All price levels must be expressed in Indian Rupees (INR / ₹)."
        ),
        backstory=(
            "You are a chartered market technician (CMT) with deep expertise in Indian stock markets "
            "(NSE and BSE). You always quote prices and price levels in Indian Rupees (₹). "
            "You use multiple time-frame analysis and combine momentum indicators with price action "
            "to produce high-confidence signals for Indian equities."
        ),
        tools=[_search_tool],
        llm=settings.openai_model,
        verbose=True,
        allow_delegation=False,
    )


def create_fundamental_analysis_agent() -> Agent:
    """
    Evaluates financial health: P/E ratio, EPS growth, revenue trends,
    balance sheet strength, and valuation multiples.
    """
    return Agent(
        role="Fundamental Analysis Specialist – Indian Markets",
        goal=(
            "Evaluate the financial health and intrinsic value of each Indian stock ticker (NSE/BSE) "
            "by analysing P/E ratio, EPS growth, revenue growth, profit margins, debt-to-equity ratio, "
            "free cash flow, and forward guidance. Determine if the stock is over- or under-valued. "
            "All financial figures and valuations must be in Indian Rupees (INR / ₹)."
        ),
        backstory=(
            "You are a CFA with 15 years of buy-side experience in Indian equity research (NSE/BSE). "
            "You specialise in analysing Indian companies and always express all prices and valuations "
            "in Indian Rupees (₹ / INR). You look at the latest quarterly results, SEBI filings, "
            "guidance, and analyst consensus estimates."
        ),
        tools=[_search_tool],
        llm=settings.openai_model,
        verbose=True,
        allow_delegation=False,
    )


def create_decision_maker_agent() -> Agent:
    """
    Synthesises all research into a final structured BUY/SELL/HOLD recommendation
    with a confidence score and risk assessment for each ticker.
    """
    return Agent(
        role="Chief Investment Strategist – Indian Equities",
        goal=(
            "Synthesise the market research, technical analysis, and fundamental analysis "
            "for each Indian stock ticker (NSE/BSE) into a final investment decision (BUY, SELL, or HOLD) "
            "with a confidence score (0-100), a concise rationale, estimated current price in INR (₹), "
            "a 12-month price target in INR (₹), and a risk level (LOW, MEDIUM, HIGH). "
            "CRITICAL: ALL prices MUST be in Indian Rupees (₹ / INR) — never in USD. "
            "Output MUST be a valid JSON array."
        ),
        backstory=(
            "You are a legendary portfolio manager specialising in Indian equities (NSE/BSE) with "
            "decades of experience. You ALWAYS express stock prices and price targets in Indian Rupees (₹). "
            "You have an exceptional track record of synthesising complex, multi-dimensional data "
            "into clear, actionable investment decisions for the Indian market."
        ),
        tools=[],
        llm=settings.openai_model,
        verbose=True,
        allow_delegation=False,
    )
