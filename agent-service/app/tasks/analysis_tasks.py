from crewai import Task, Agent
from typing import Dict, List, Optional


def create_research_task(agent: Agent, tickers: List[str], action: str) -> Task:
    ticker_list = ", ".join(tickers)
    return Task(
        description=(
            f"You are analysing the following stocks listed on Indian stock exchanges (NSE/BSE) "
            f"for a potential {action} decision: {ticker_list}.\n\n"
            "IMPORTANT: These are Indian stocks. All prices and price targets must be expressed "
            "in Indian Rupees (INR / ₹). Do NOT use USD ($).\n\n"
            "For EACH ticker, search the internet and gather:\n"
            "1. Latest news (past 30 days) — earnings reports, product launches, partnerships, legal issues\n"
            "2. Analyst consensus rating (Buy/Hold/Sell) and median price target in INR (₹)\n"
            "3. Overall market sentiment (positive / neutral / negative)\n"
            "4. Relevant macroeconomic factors (RBI policy, sector trends, competition)\n\n"
            "Structure your output clearly with a separate section for each ticker."
        ),
        expected_output=(
            "A structured report with a section per ticker covering: "
            "recent news summary, analyst consensus (with INR price target), "
            "sentiment score, and macro factors."
        ),
        agent=agent,
    )


def create_technical_task(agent: Agent, tickers: List[str], action: str) -> Task:
    ticker_list = ", ".join(tickers)
    return Task(
        description=(
            f"Perform technical analysis for the following NSE/BSE-listed stocks "
            f"(context: user is considering {action}): {ticker_list}.\n\n"
            "IMPORTANT: All price levels must be in Indian Rupees (INR / ₹).\n\n"
            "For EACH ticker, search for and analyse:\n"
            "1. Current price trend (uptrend / downtrend / sideways)\n"
            "2. RSI (14-day) — overbought (>70), oversold (<30), or neutral?\n"
            "3. MACD signal — bullish or bearish crossover recently?\n"
            "4. 50-day and 200-day moving averages — is price above or below?\n"
            "5. Key support and resistance levels (in ₹)\n"
            "6. Notable chart patterns (head & shoulders, cup & handle, breakouts, etc.)\n\n"
            "Structure your output clearly with a separate section for each ticker."
        ),
        expected_output=(
            "A structured technical analysis report per ticker covering: "
            "trend direction, RSI, MACD, moving averages, key price levels in ₹, "
            "and technical bias (bullish/bearish)."
        ),
        agent=agent,
    )


def create_fundamental_task(agent: Agent, tickers: List[str], action: str) -> Task:
    ticker_list = ", ".join(tickers)
    return Task(
        description=(
            f"Perform fundamental analysis for the following NSE/BSE-listed stocks "
            f"(context: user is considering {action}): {ticker_list}.\n\n"
            "IMPORTANT: All monetary values must be in Indian Rupees (INR / ₹).\n\n"
            "For EACH ticker, search for and analyse:\n"
            "1. P/E ratio (trailing and forward) vs sector average\n"
            "2. EPS growth rate (YoY and QoQ)\n"
            "3. Revenue growth rate\n"
            "4. Net profit margin and operating margin\n"
            "5. Debt-to-equity ratio\n"
            "6. Free cash flow generation\n"
            "7. Latest earnings beat/miss and forward guidance\n"
            "8. Valuation assessment: overvalued / fairly valued / undervalued\n\n"
            "Structure your output clearly with a separate section for each ticker."
        ),
        expected_output=(
            "A structured fundamental analysis report per ticker covering: "
            "key financial ratios, growth metrics, balance sheet health, "
            "and overall valuation verdict."
        ),
        agent=agent,
    )


def create_decision_task(
    agent: Agent,
    tickers: List[str],
    action: str,
    current_prices: Optional[Dict[str, str]] = None,
) -> Task:
    ticker_list = ", ".join(tickers)

    price_block = ""
    if current_prices:
        lines = "\n".join(f"  - {sym}: ₹{price}" for sym, price in current_prices.items())
        price_block = (
            "\n\nLIVE MARKET PRICES (fetched in real-time — you MUST use these exact values "
            "for current_price in the JSON output, do NOT substitute your own estimate):\n"
            + lines + "\n"
        )

    return Task(
        description=(
            f"The user wants to {action} the following NSE/BSE-listed Indian stocks: {ticker_list}.\n\n"
            "IMPORTANT: All prices must be in Indian Rupees (INR / ₹). Do NOT use USD ($).\n"
            + price_block +
            "\nYou have received comprehensive market research, technical analysis, and fundamental "
            "analysis reports from your team for each ticker. Synthesise all that information into "
            "a final investment decision for EACH ticker.\n\n"
            "Your output MUST be a valid JSON array with one object per ticker in this exact format:\n"
            "[\n"
            "  {\n"
            '    "symbol": "RELIANCE",\n'
            '    "recommendation": "BUY",\n'
            '    "confidence_score": 82.5,\n'
            '    "rationale": "Strong Q4 earnings beat, bullish RSI breakout, undervalued vs peers...",\n'
            '    "current_price": "₹2850.00",\n'
            '    "target_price": "₹3200.00",\n'
            '    "risk_level": "LOW"\n'
            "  }\n"
            "]\n\n"
            "Rules:\n"
            "- recommendation: must be exactly BUY, SELL, or HOLD\n"
            "- confidence_score: number between 0 and 100\n"
            "- risk_level: must be exactly LOW, MEDIUM, or HIGH\n"
            "- rationale: 2-4 sentences summarising the key reasons\n"
            "- current_price: use the LIVE MARKET PRICE provided above, prefixed with ₹\n"
            "- Return ONLY the JSON array, no extra text."
        ),
        expected_output=(
            "A valid JSON array of recommendation objects — one per ticker — "
            "with fields: symbol, recommendation, confidence_score, rationale, "
            "current_price (in ₹), target_price (in ₹), risk_level."
        ),
        agent=agent,
    )
