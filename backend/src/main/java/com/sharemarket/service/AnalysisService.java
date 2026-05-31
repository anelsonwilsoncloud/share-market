package com.sharemarket.service;

import com.sharemarket.config.AgentServiceClient;
import com.sharemarket.dto.*;
import com.sharemarket.model.*;
import io.quarkus.vertx.ConsumeEvent;
import io.smallrye.common.annotation.RunOnVirtualThread;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;
import org.eclipse.microprofile.config.inject.ConfigProperty;
import org.eclipse.microprofile.rest.client.inject.RestClient;
import org.jboss.logging.Logger;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.UUID;

@ApplicationScoped
public class AnalysisService {

    private static final Logger LOG = Logger.getLogger(AnalysisService.class);

    @Inject
    @RestClient
    AgentServiceClient agentServiceClient;

    @ConfigProperty(name = "backend.callback.base-url", defaultValue = "http://backend:8080")
    String backendCallbackBaseUrl;

    // ── Create a new analysis session ──────────────────────────────────────────

    @Transactional
    public AnalysisSession createSession(AnalysisRequestDto request) {
        AnalysisSession session = new AnalysisSession();
        session.action = ActionType.valueOf(request.action.toUpperCase());
        session.status = SessionStatus.PENDING;

        for (String symbol : request.tickers) {
            Ticker ticker = new Ticker();
            ticker.symbol = symbol.toUpperCase().trim();
            ticker.session = session;
            session.tickers.add(ticker);
        }

        session.persist();
        LOG.infof("Created analysis session %s for action %s with %d tickers",
                session.id, session.action, session.tickers.size());
        return session;
    }

    // ── Dispatch to agent-service (consumed from Vert.x event bus on a virtual thread) ───

    @ConsumeEvent("dispatch-analysis")
    @RunOnVirtualThread
    public void dispatchToAgentService(DispatchRequestEvent event) {
        UUID sessionId = event.sessionId;
        List<String> tickers = event.tickers;
        String action = event.action;

        updateStatus(sessionId, SessionStatus.PROCESSING);

        String callbackUrl = backendCallbackBaseUrl
                + "/internal/sessions/" + sessionId + "/result";

        AgentAnalysisRequestDto agentRequest = new AgentAnalysisRequestDto();
        agentRequest.sessionId   = sessionId;
        agentRequest.tickers     = tickers;
        agentRequest.action      = action;
        agentRequest.callbackUrl = callbackUrl;

        try {
            LOG.infof("Dispatching session %s to agent-service", sessionId);
            agentServiceClient.triggerAnalysis(agentRequest);
        } catch (Exception e) {
            LOG.errorf(e, "Failed to dispatch session %s to agent-service", sessionId);
            markFailed(sessionId, "Failed to contact agent-service: " + e.getMessage());
        }
    }

    // ── Handle callback from agent-service ────────────────────────────────────

    @Transactional
    public void processAgentCallback(UUID sessionId, AgentResultCallbackDto callback) {
        AnalysisSession session = AnalysisSession.findByIdOrThrow(sessionId);

        if (!callback.success) {
            LOG.warnf("Agent-service reported failure for session %s: %s", sessionId, callback.errorMessage);
            session.status = SessionStatus.FAILED;
            session.completedAt = OffsetDateTime.now();
            session.errorMessage = callback.errorMessage;
            session.persist();
            return;
        }

        // Save agent reports
        if (callback.agentReports != null) {
            for (AgentResultCallbackDto.AgentReportDto reportDto : callback.agentReports) {
                AgentReport report = new AgentReport();
                report.session   = session;
                report.agentName = reportDto.agentName;
                report.rawOutput = reportDto.rawOutput;
                report.persist();
            }
        }

        // Save per-ticker recommendations
        if (callback.recommendations != null) {
            for (AgentResultCallbackDto.TickerRecommendationDto recDto : callback.recommendations) {
                TickerRecommendation rec = new TickerRecommendation();
                rec.session         = session;
                rec.symbol          = recDto.symbol;
                rec.recommendation  = recDto.recommendation;
                rec.confidenceScore = recDto.confidenceScore;
                rec.rationale       = recDto.rationale;
                rec.currentPrice    = recDto.currentPrice;
                rec.targetPrice     = recDto.targetPrice;
                rec.riskLevel       = recDto.riskLevel;
                rec.persist();
            }
        }

        session.status = SessionStatus.COMPLETED;
        session.completedAt = OffsetDateTime.now();
        session.persist();

        LOG.infof("Session %s completed with %d recommendations",
                sessionId, callback.recommendations == null ? 0 : callback.recommendations.size());
    }

    // ── Build status DTO ──────────────────────────────────────────────────────

    @Transactional
    public SessionStatusDto getSessionStatus(UUID sessionId) {
        AnalysisSession session = AnalysisSession.findByIdOrThrow(sessionId);
        List<TickerRecommendation> recommendations = TickerRecommendation.findBySessionId(sessionId);

        SessionStatusDto dto = new SessionStatusDto();
        dto.sessionId    = session.id;
        dto.status       = session.status.name();
        dto.action       = session.action.name();
        dto.createdAt    = session.createdAt;
        dto.completedAt  = session.completedAt;
        dto.errorMessage = session.errorMessage;
        dto.recommendations = recommendations.stream().map(r -> {
            SessionStatusDto.RecommendationDto rec = new SessionStatusDto.RecommendationDto();
            rec.symbol          = r.symbol;
            rec.recommendation  = r.recommendation;
            rec.confidenceScore = r.confidenceScore;
            rec.rationale       = r.rationale;
            rec.currentPrice    = r.currentPrice;
            rec.targetPrice     = r.targetPrice;
            rec.riskLevel       = r.riskLevel;
            return rec;
        }).toList();

        return dto;
    }

    // ── Helpers ───────────────────────────────────────────────────────────────

    @Transactional
    public void updateStatus(UUID sessionId, SessionStatus status) {
        AnalysisSession session = AnalysisSession.findByIdOrThrow(sessionId);
        session.status = status;
        session.persist();
    }

    @Transactional
    public void markFailed(UUID sessionId, String errorMessage) {
        AnalysisSession session = AnalysisSession.findByIdOrThrow(sessionId);
        session.status = SessionStatus.FAILED;
        session.completedAt = OffsetDateTime.now();
        session.errorMessage = errorMessage;
        session.persist();
    }
}

