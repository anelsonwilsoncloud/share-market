package com.sharemarket.dto;

import java.math.BigDecimal;
import java.util.List;
import java.util.UUID;

/**
 * Callback payload posted by the Python agent-service to
 * POST /internal/sessions/{id}/result when analysis is complete.
 */
public class AgentResultCallbackDto {

    public UUID sessionId;
    public boolean success;
    public String errorMessage;
    public List<AgentReportDto> agentReports;
    public List<TickerRecommendationDto> recommendations;

    public static class AgentReportDto {
        public String agentName;
        public String rawOutput;
    }

    public static class TickerRecommendationDto {
        public String symbol;
        public String recommendation;
        public BigDecimal confidenceScore;
        public String rationale;
        public String currentPrice;
        public String targetPrice;
        public String riskLevel;
    }
}

