package com.sharemarket.dto;

import java.util.List;
import java.util.UUID;

/**
 * Payload sent by Quarkus backend to the Python agent-service
 * POST /analyze to kick off the CrewAI analysis.
 */
public class AgentAnalysisRequestDto {

    public UUID sessionId;
    public List<String> tickers;
    public String action;
    public String callbackUrl;
}

