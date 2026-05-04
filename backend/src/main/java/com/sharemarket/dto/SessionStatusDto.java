package com.sharemarket.dto;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.UUID;

/**
 * Response for GET /api/v1/sessions/{id}/status
 */
public class SessionStatusDto {

    public UUID sessionId;
    public String status;
    public String action;
    public OffsetDateTime createdAt;
    public OffsetDateTime completedAt;
    public String errorMessage;
    public List<RecommendationDto> recommendations;

    public static class RecommendationDto {
        public String symbol;
        public String recommendation;
        public BigDecimal confidenceScore;
        public String rationale;
        public String currentPrice;
        public String targetPrice;
        public String riskLevel;
    }
}

