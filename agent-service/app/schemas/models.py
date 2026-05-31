from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from typing import List, Optional
from uuid import UUID
from decimal import Decimal


def _camel_config():
    return ConfigDict(alias_generator=to_camel, populate_by_name=True)


class AnalysisRequest(BaseModel):
    model_config = _camel_config()

    session_id: UUID
    tickers: List[str]
    action: str          # "BUY" or "SELL"
    callback_url: str


class AgentReportDto(BaseModel):
    model_config = _camel_config()   # agentName, rawOutput

    agent_name: str
    raw_output: str


class TickerRecommendationDto(BaseModel):
    model_config = _camel_config()   # confidenceScore, riskLevel, currentPrice, targetPrice

    symbol: str
    recommendation: str   # BUY, SELL, HOLD
    confidence_score: Decimal
    rationale: str
    current_price: Optional[str] = None
    target_price: Optional[str] = None
    risk_level: Optional[str] = None  # LOW, MEDIUM, HIGH


class AnalysisCallbackPayload(BaseModel):
    model_config = _camel_config()   # sessionId, errorMessage, agentReports

    session_id: UUID
    success: bool
    error_message: Optional[str] = None
    agent_reports: Optional[List[AgentReportDto]] = None
    recommendations: Optional[List[TickerRecommendationDto]] = None

