from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from decimal import Decimal


class AnalysisRequest(BaseModel):
    session_id: UUID
    tickers: List[str]
    action: str          # "BUY" or "SELL"
    callback_url: str


class AgentReportDto(BaseModel):
    agent_name: str
    raw_output: str


class TickerRecommendationDto(BaseModel):
    symbol: str
    recommendation: str   # BUY, SELL, HOLD
    confidence_score: Decimal
    rationale: str
    current_price: Optional[str] = None
    target_price: Optional[str] = None
    risk_level: Optional[str] = None  # LOW, MEDIUM, HIGH


class AnalysisCallbackPayload(BaseModel):
    session_id: UUID
    success: bool
    error_message: Optional[str] = None
    agent_reports: Optional[List[AgentReportDto]] = None
    recommendations: Optional[List[TickerRecommendationDto]] = None

