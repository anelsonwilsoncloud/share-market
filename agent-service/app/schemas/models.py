from pydantic import BaseModel
from pydantic.alias_generators import to_camel
from pydantic import ConfigDict
from typing import List, Optional
from uuid import UUID
from decimal import Decimal


def _camel_config() -> ConfigDict:
    """Pydantic config that serialises field names as camelCase (for Java/Jackson)."""
    return ConfigDict(alias_generator=to_camel, populate_by_name=True)


class AnalysisRequest(BaseModel):
    model_config = _camel_config()   # accept sessionId, callbackUrl from Java/Jackson

    session_id: UUID
    tickers: List[str]
    action: str          # "BUY" or "SELL"
    callback_url: str


class AgentReportDto(BaseModel):
    model_config = _camel_config()   # agent_name → agentName, raw_output → rawOutput

    agent_name: str
    raw_output: str


class TickerRecommendationDto(BaseModel):
    model_config = _camel_config()   # confidence_score → confidenceScore, etc.

    symbol: str
    recommendation: str   # BUY, SELL, HOLD
    confidence_score: Decimal
    rationale: str
    current_price: Optional[str] = None
    target_price: Optional[str] = None
    risk_level: Optional[str] = None  # LOW, MEDIUM, HIGH


class AnalysisCallbackPayload(BaseModel):
    model_config = _camel_config()   # session_id → sessionId, etc.

    session_id: UUID
    success: bool
    error_message: Optional[str] = None
    agent_reports: Optional[List[AgentReportDto]] = None
    recommendations: Optional[List[TickerRecommendationDto]] = None

