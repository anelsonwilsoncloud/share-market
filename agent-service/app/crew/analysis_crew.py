import json
import logging
import re
import time
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

import requests as _requests
from crewai import Crew, Process

from app.agents.stock_agents import (
    create_market_research_agent,
    create_technical_analysis_agent,
    create_fundamental_analysis_agent,
    create_decision_maker_agent,
)
from app.schemas.models import AgentReportDto, TickerRecommendationDto
from app.tasks.analysis_tasks import (
    create_research_task,
    create_technical_task,
    create_fundamental_task,
    create_decision_task,
)

logger = logging.getLogger(__name__)


# ── Live price fetching ───────────────────────────────────────────────────────

_BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://finance.yahoo.com/",
}


def _yahoo_price(symbol: str) -> Optional[float]:
    """
    Try Yahoo Finance v8 API on query1 then query2.
    Uses `requests` (not httpx) – Yahoo Finance blocks httpx TLS fingerprint.
    Returns float price, or None on 404 / rate-limit / error.
    """
    params = {"range": "1d", "interval": "1d", "includePrePost": "false"}
    for host in ("query1.finance.yahoo.com", "query2.finance.yahoo.com"):
        url = f"https://{host}/v8/finance/chart/{symbol}"
        try:
            r = _requests.get(
                url, headers=_BROWSER_HEADERS, params=params,
                verify=False, timeout=10,
            )
            if r.status_code == 200:
                meta = r.json()["chart"]["result"][0]["meta"]
                raw = float(
                    meta.get("regularMarketPrice")
                    or meta.get("previousClose")
                    or 0
                )
                if raw > 0:
                    return raw
            elif r.status_code == 404:
                return None   # symbol not on this exchange
            elif r.status_code == 429:
                logger.debug("Yahoo 429 on %s for %s, trying next host", host, symbol)
        except Exception as exc:
            logger.debug("Yahoo error (%s) for %s: %s", host, symbol, exc)
    return None


def _yahoo_search_symbol(query: str) -> Optional[str]:
    """
    Use Yahoo Finance search API to resolve a short ticker to the correct
    Yahoo symbol (e.g. 'MTAR' → 'MTARTECH.BO').
    Prefers BSE (.BO) first, then NSE (.NS).
    """
    try:
        r = _requests.get(
            "https://query1.finance.yahoo.com/v1/finance/search",
            headers=_BROWSER_HEADERS,
            params={
                "q": query, "lang": "en-US", "region": "IN",
                "quotesCount": 5, "newsCount": 0,
            },
            verify=False, timeout=8,
        )
        if r.status_code == 200:
            quotes = r.json().get("quotes", [])
            for exchange_suffix in (".BO", ".NS"):   # BSE first
                for q in quotes:
                    sym = q.get("symbol", "")
                    if sym.endswith(exchange_suffix):
                        logger.info("Symbol search: '%s' → '%s'", query, sym)
                        return sym
    except Exception as exc:
        logger.debug("Yahoo search error for %s: %s", query, exc)
    return None


def _nse_price(symbol: str) -> Optional[float]:
    """Fetch price from NSE India public API (last-resort fallback)."""
    try:
        session = _requests.Session()
        session.verify = False
        session.get(
            "https://www.nseindia.com/",
            headers={**_BROWSER_HEADERS, "Accept": "text/html,application/xhtml+xml,*/*"},
            timeout=15,
        )
        time.sleep(0.5)
        r = session.get(
            f"https://www.nseindia.com/api/quote-equity?symbol={symbol}",
            headers=_BROWSER_HEADERS, timeout=10,
        )
        if r.status_code == 200:
            data = r.json()
            raw = (
                data.get("priceInfo", {}).get("lastPrice")
                or data.get("priceInfo", {}).get("previousClose")
            )
            if raw:
                return float(raw)
    except Exception as exc:
        logger.debug("NSE API error for %s: %s", symbol, exc)
    return None


def _fetch_live_prices(tickers: List[str]) -> Dict[str, str]:
    """
    Fetch real-time prices for each ticker.
    Strategy:
      1. Yahoo Finance: {ticker}.BO (BSE first), {ticker}.NS, bare ticker.
      2. Yahoo search fallback (handles MTAR → MTARTECH.BO).
      3. NSE India API last resort.

    Stores BOTH the input key (e.g. "MTAR") AND the resolved base key
    (e.g. "MTARTECH") so the override loop matches regardless of what the LLM wrote.
    """
    prices: Dict[str, str] = {}
    for ticker in tickers:
        raw_price: Optional[float] = None
        resolved_base = ticker

        # 1) Direct lookup: BSE → NSE → bare
        for suffix in [".BO", ".NS", ""]:
            p = _yahoo_price(f"{ticker}{suffix}")
            if p:
                raw_price = p
                logger.info("Yahoo live price for %s%s: ₹%.2f", ticker, suffix, p)
                break

        # 2) Symbol-search fallback
        if not raw_price:
            canonical = _yahoo_search_symbol(ticker)
            if canonical:
                p = _yahoo_price(canonical)
                if p:
                    raw_price = p
                    resolved_base = canonical.split(".")[0]   # e.g. "MTARTECH"
                    logger.info(
                        "Yahoo search resolved %s → %s: ₹%.2f", ticker, canonical, p
                    )

        # 3) NSE India API fallback
        if not raw_price:
            p = _nse_price(ticker)
            if p:
                raw_price = p
                logger.info("NSE API live price for %s: ₹%.2f", ticker, p)

        if raw_price:
            formatted = f"{raw_price:,.2f}"
            prices[ticker.upper()] = formatted
            if resolved_base.upper() != ticker.upper():
                prices[resolved_base.upper()] = formatted
        else:
            logger.warning("Could not fetch live price for %s — LLM will estimate", ticker)

    logger.info("Prices dict: %s", prices)
    return prices


def _apply_live_prices(
    recommendations: List[TickerRecommendationDto],
    live_prices: Dict[str, str],
) -> None:
    """Override current_price in each recommendation with authoritative live data."""
    for rec in recommendations:
        sym = rec.symbol.upper().replace(".NS", "").replace(".BO", "")
        if sym in live_prices:
            rec.current_price = f"₹{live_prices[sym]}"
            logger.info("Price override applied: %s → ₹%s", sym, live_prices[sym])
        else:
            logger.warning(
                "No live price for '%s' (available keys: %s)", sym, list(live_prices)
            )


# ── Crew runner ───────────────────────────────────────────────────────────────

def run_analysis_crew(
    tickers: List[str],
    action: str,
) -> Tuple[List[AgentReportDto], List[TickerRecommendationDto]]:
    """
    Assemble and run the CrewAI multi-agent crew for stock analysis.
    Returns (agent_reports, recommendations).

    If the LLM is unreachable (e.g. blocked by a corporate proxy) the function
    catches the exception and returns fallback HOLD recommendations with live
    prices applied, instead of propagating the error.
    """
    # ── Fetch live prices BEFORE running the crew ─────────────────────────────
    live_prices = _fetch_live_prices(tickers)

    # ── Instantiate agents ────────────────────────────────────────────────────
    research_agent    = create_market_research_agent()
    technical_agent   = create_technical_analysis_agent()
    fundamental_agent = create_fundamental_analysis_agent()
    decision_agent    = create_decision_maker_agent()

    # ── Create tasks ──────────────────────────────────────────────────────────
    research_task    = create_research_task(research_agent, tickers, action)
    technical_task   = create_technical_task(technical_agent, tickers, action)
    fundamental_task = create_fundamental_task(fundamental_agent, tickers, action)
    decision_task    = create_decision_task(
        decision_agent, tickers, action, current_prices=live_prices
    )

    crew = Crew(
        agents=[research_agent, technical_agent, fundamental_agent, decision_agent],
        tasks=[research_task, technical_task, fundamental_task, decision_task],
        process=Process.sequential,
        verbose=True,
    )

    task_agent_pairs = [
        ("MarketResearchAgent",      research_task),
        ("TechnicalAnalysisAgent",   technical_task),
        ("FundamentalAnalysisAgent", fundamental_task),
        ("DecisionMakerAgent",       decision_task),
    ]

    # ── Run — catch LLM failures and return HOLD fallback ────────────────────
    try:
        crew.kickoff()

        agent_reports: List[AgentReportDto] = [
            AgentReportDto(
                agent_name=name,
                raw_output=(task.output.raw if task.output else "") or "",
            )
            for name, task in task_agent_pairs
        ]
        decision_output = decision_task.output.raw if decision_task.output else ""
        recommendations = _parse_recommendations(decision_output, tickers)

    except Exception as llm_exc:
        logger.error(
            "LLM call failed (OpenAI may be blocked by corporate proxy): %s", llm_exc
        )
        agent_reports = [
            AgentReportDto(agent_name=name, raw_output=f"LLM unavailable: {llm_exc}")
            for name, _ in task_agent_pairs
        ]
        recommendations = _parse_recommendations("", tickers)   # returns HOLD fallback

    # ── Override current_price with authoritative live value ──────────────────
    _apply_live_prices(recommendations, live_prices)

    return agent_reports, recommendations


# ── JSON parser ───────────────────────────────────────────────────────────────

def _parse_recommendations(
    raw_output: str,
    tickers: List[str],
) -> List[TickerRecommendationDto]:
    """
    Extract JSON array from the DecisionMaker output.
    Falls back to HOLD for all tickers if output is empty or unparseable.
    """
    try:
        json_match = re.search(r"\[.*\]", raw_output, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            return [
                TickerRecommendationDto(
                    symbol=item.get("symbol", "UNKNOWN"),
                    recommendation=item.get("recommendation", "HOLD").upper(),
                    confidence_score=Decimal(str(item.get("confidence_score", 50.0))),
                    rationale=item.get("rationale", "See agent report for details."),
                    current_price=item.get("current_price"),
                    target_price=item.get("target_price"),
                    risk_level=item.get("risk_level", "MEDIUM").upper(),
                )
                for item in data
            ]
    except (json.JSONDecodeError, KeyError, ValueError) as exc:
        logger.warning("Failed to parse decision output as JSON: %s", exc)

    # Fallback — HOLD for every requested ticker
    return [
        TickerRecommendationDto(
            symbol=ticker,
            recommendation="HOLD",
            confidence_score=Decimal("50.00"),
            rationale=(
                "Analysis completed but structured output could not be parsed. "
                "Please review the agent reports for detailed findings."
            ),
            risk_level="MEDIUM",
        )
        for ticker in tickers
    ]
