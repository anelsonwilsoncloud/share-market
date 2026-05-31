package com.sharemarket.dto;

import java.util.List;
import java.util.UUID;

/**
 * Event payload sent over the Vert.x event bus to trigger
 * an async dispatch to the agent-service.
 */
public class DispatchRequestEvent {

    public UUID sessionId;
    public List<String> tickers;
    public String action;

    public DispatchRequestEvent() {}

    public DispatchRequestEvent(UUID sessionId, List<String> tickers, String action) {
        this.sessionId = sessionId;
        this.tickers   = tickers;
        this.action    = action;
    }
}

