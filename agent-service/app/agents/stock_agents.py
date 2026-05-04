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
        role="Senior Market Research Analyst",
        goal=(
            "Gather the most recent and relevant news, analyst ratings, market sentiment, "
            "and macro-economic context for each provided stock ticker. "
            "Focus on events from the past 30 days that could influence the stock price."
        ),
        backstory=(
            "You are a seasoned market research analyst with 20 years of experience covering "
            "global equities. You excel at quickly identifying the most material information "
            "about a stock from news sources, analyst reports, and macroeconomic data. "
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
        role="Expert Technical Analyst",
        goal=(
            "Identify key technical signals for each stock ticker including price trend "
            "(bullish/bearish), RSI levels, MACD crossovers, moving average positions, "
            "key support and resistance levels, and volume patterns."
        ),
        backstory=(
            "You are a chartered market technician (CMT) with expertise in reading price charts "
            "and identifying technical patterns. You use multiple time frame analysis and combine "
            "momentum indicators with price action to produce high-confidence signals. "
            "You search for the latest price data and technical analysis published online."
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
        role="Fundamental Analysis Specialist",
        goal=(
            "Evaluate the financial health and intrinsic value of each ticker by analysing "
            "P/E ratio, EPS growth, revenue growth, profit margins, debt-to-equity ratio, "
            "free cash flow, and forward guidance. Determine if the stock is over- or under-valued."
        ),
        backstory=(
            "You are a CFA with 15 years of buy-side experience in equity research. "
            "You specialise in bottom-up fundamental analysis, DCF modelling, and comparing "
            "companies against their sector peers. You always look for the latest quarterly "
            "earnings data, guidance, and analyst consensus estimates."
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
        role="Chief Investment Strategist",
        goal=(
            "Synthesise the market research, technical analysis, and fundamental analysis "
            "for each ticker into a final investment decision (BUY, SELL, or HOLD) with a "
            "confidence score (0-100), a concise rationale, estimated current price, "
            "a 12-month price target, and a risk level (LOW, MEDIUM, HIGH). "
            "Output MUST be a valid JSON array."
        ),
        backstory=(
            "You are a legendary portfolio manager with decades of experience at top-tier "
            "hedge funds. You have an exceptional track record of synthesising complex, "
            "multi-dimensional data into clear, actionable investment decisions. "
            "You are known for your discipline, risk management, and ability to weigh "
            "conflicting signals. You always justify your decisions with specific evidence."
        ),
        tools=[],
        llm=settings.openai_model,
        verbose=True,
        allow_delegation=False,
    )

