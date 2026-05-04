import json
import re
from decimal import Decimal
from typing import List, Tuple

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


def run_analysis_crew(
    tickers: List[str],
    action: str,
) -> Tuple[List[AgentReportDto], List[TickerRecommendationDto]]:
    """
    Assemble and run the CrewAI multi-agent crew for stock analysis.
    Returns (agent_reports, recommendations).
    """
    # ── Instantiate agents ────────────────────────────────────────────────────
    research_agent    = create_market_research_agent()
    technical_agent   = create_technical_analysis_agent()
    fundamental_agent = create_fundamental_analysis_agent()
    decision_agent    = create_decision_maker_agent()

    # ── Create tasks ──────────────────────────────────────────────────────────
    research_task    = create_research_task(research_agent, tickers, action)
    technical_task   = create_technical_task(technical_agent, tickers, action)
    fundamental_task = create_fundamental_task(fundamental_agent, tickers, action)
    decision_task    = create_decision_task(decision_agent, tickers, action)

    # ── Assemble crew (sequential process) ───────────────────────────────────
    crew = Crew(
        agents=[research_agent, technical_agent, fundamental_agent, decision_agent],
        tasks=[research_task, technical_task, fundamental_task, decision_task],
        process=Process.sequential,
        verbose=True,
    )

    # ── Run ───────────────────────────────────────────────────────────────────
    result = crew.kickoff()

    # ── Collect per-agent outputs ─────────────────────────────────────────────
    agent_reports: List[AgentReportDto] = []
    task_agent_pairs = [
        ("MarketResearchAgent",      research_task),
        ("TechnicalAnalysisAgent",   technical_task),
        ("FundamentalAnalysisAgent", fundamental_task),
        ("DecisionMakerAgent",       decision_task),
    ]
    for agent_name, task in task_agent_pairs:
        output = task.output.raw if task.output else ""
        agent_reports.append(AgentReportDto(agent_name=agent_name, raw_output=output or ""))

    # ── Parse final decision task output into structured recommendations ───────
    decision_output = decision_task.output.raw if decision_task.output else ""
    recommendations = _parse_recommendations(decision_output, tickers)

    return agent_reports, recommendations


def _parse_recommendations(
    raw_output: str,
    tickers: List[str],
) -> List[TickerRecommendationDto]:
    """
    Extract the JSON array from the DecisionMaker agent's output.
    Falls back to a neutral HOLD recommendation if parsing fails.
    """
    try:
        # Try to extract JSON array from the output (may have surrounding text)
        json_match = re.search(r"\[.*\]", raw_output, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            recommendations = []
            for item in data:
                rec = TickerRecommendationDto(
                    symbol=item.get("symbol", "UNKNOWN"),
                    recommendation=item.get("recommendation", "HOLD").upper(),
                    confidence_score=Decimal(str(item.get("confidence_score", 50.0))),
                    rationale=item.get("rationale", "See agent report for details."),
                    current_price=item.get("current_price"),
                    target_price=item.get("target_price"),
                    risk_level=item.get("risk_level", "MEDIUM").upper(),
                )
                recommendations.append(rec)
            return recommendations
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"[WARN] Failed to parse decision output as JSON: {e}")

    # Fallback — create HOLD for all tickers with a note
    return [
        TickerRecommendationDto(
            symbol=ticker,
            recommendation="HOLD",
            confidence_score=Decimal("50.00"),
            rationale="Analysis completed but structured output could not be parsed. "
                      "Please review the agent reports for detailed findings.",
            risk_level="MEDIUM",
        )
        for ticker in tickers
    ]

