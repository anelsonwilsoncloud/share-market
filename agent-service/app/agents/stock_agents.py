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
            "and macro-economic context for each provided NSE/BSE-listed stock ticker. "
            "All price targets must be in Indian Rupees (INR / ₹). "
            "Focus on events from the past 30 days that could influence the stock price."
        ),
        backstory=(
            "You are a seasoned market research analyst with 20 years of experience covering "
            "Indian equities on the NSE and BSE. You are deeply familiar with SEBI regulations, "
            "RBI monetary policy, and Indian sector dynamics. You excel at identifying material "
            "information from news sources, analyst reports, and macroeconomic data. "
            "You always quote prices in INR (₹) and cite your sources."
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
            "Identify key technical signals for each NSE/BSE-listed stock ticker including "
            "price trend (bullish/bearish), RSI levels, MACD crossovers, moving average positions, "
            "key support and resistance levels (in ₹), and volume patterns."
        ),
        backstory=(
            "You are a chartered market technician (CMT) specialising in Indian equity markets. "
            "You have 15 years of experience analysing NSE and BSE charts. You use multiple "
            "time-frame analysis and combine momentum indicators with price action to produce "
            "high-confidence signals. All price levels you quote are in Indian Rupees (₹)."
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
            "Evaluate the financial health and intrinsic value of each NSE/BSE-listed ticker "
            "by analysing P/E ratio, EPS growth, revenue growth, profit margins, debt-to-equity, "
            "free cash flow, and forward guidance. All monetary values must be in INR (₹). "
            "Determine if the stock is over- or under-valued relative to Indian sector peers."
        ),
        backstory=(
            "You are a CFA with 15 years of buy-side experience in Indian equity research. "
            "You specialise in bottom-up fundamental analysis of NSE/BSE companies, DCF modelling "
            "in INR, and comparing companies against their BSE sector peers. You always reference "
            "the latest quarterly results filed with NSE/BSE and SEBI disclosures."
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
            "for each NSE/BSE-listed ticker into a final investment decision (BUY, SELL, or HOLD) "
            "with a confidence score (0-100), a concise rationale, the current price in INR (₹), "
            "a 12-month price target in INR (₹), and a risk level (LOW, MEDIUM, HIGH). "
            "Output MUST be a valid JSON array."
        ),
        backstory=(
            "You are a legendary portfolio manager with decades of experience managing "
            "large-cap Indian equity portfolios. You have an exceptional track record of "
            "synthesising complex, multi-dimensional data on NSE/BSE stocks into clear, "
            "actionable investment decisions denominated in Indian Rupees (₹). "
            "You always justify your decisions with specific evidence and never use USD."
        ),
        tools=[],
        llm=settings.openai_model,
        verbose=True,
        allow_delegation=False,
    )
