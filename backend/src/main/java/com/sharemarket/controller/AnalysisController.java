package com.sharemarket.controller;

import com.sharemarket.dto.AgentReportResponseDto;
import com.sharemarket.dto.AnalysisRequestDto;
import com.sharemarket.dto.DispatchRequestEvent;
import com.sharemarket.dto.SessionStatusDto;
import com.sharemarket.model.AgentReport;
import com.sharemarket.model.AnalysisSession;
import com.sharemarket.service.AnalysisService;
import io.vertx.mutiny.core.eventbus.EventBus;
import jakarta.inject.Inject;
import jakarta.validation.Valid;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import org.jboss.logging.Logger;

import java.util.List;
import java.util.Map;
import java.util.UUID;

@Path("/api/v1")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class AnalysisController {

    private static final Logger LOG = Logger.getLogger(AnalysisController.class);

    @Inject
    AnalysisService analysisService;

    @Inject
    EventBus eventBus;

    /**
     * POST /api/v1/analysis
     * Submit tickers + BUY/SELL action. Returns session_id immediately.
     * Analysis runs asynchronously in the background.
     */
    @POST
    @Path("/analysis")
    public Response submitAnalysis(@Valid AnalysisRequestDto request) {
        LOG.infof("Received analysis request: action=%s tickers=%s", request.action, request.tickers);

        // Validate action
        if (!request.action.equalsIgnoreCase("BUY") && !request.action.equalsIgnoreCase("SELL")) {
            return Response.status(Response.Status.BAD_REQUEST)
                    .entity(Map.of("error", "Action must be BUY or SELL"))
                    .build();
        }

        // Create session synchronously, then fire-and-forget via event bus
        AnalysisSession session = analysisService.createSession(request);

        // Publish to Vert.x event bus — consumed by AnalysisService on a virtual thread
        eventBus.send("dispatch-analysis",
                new DispatchRequestEvent(session.id, request.tickers, request.action));

        return Response.accepted(Map.of(
                "sessionId", session.id,
                "status", "PENDING",
                "message", "Analysis started. Poll /api/v1/sessions/" + session.id + "/status for results."
        )).build();
    }

    /**
     * GET /api/v1/sessions/{sessionId}/status
     * Poll this endpoint until status = COMPLETED or FAILED.
     */
    @GET
    @Path("/sessions/{sessionId}/status")
    public Response getSessionStatus(@PathParam("sessionId") UUID sessionId) {
        SessionStatusDto status = analysisService.getSessionStatus(sessionId);
        return Response.ok(status).build();
    }

    /**
     * GET /api/v1/sessions/{sessionId}/reports
     * Returns raw per-agent text reports for a session.
     */
    @GET
    @Path("/sessions/{sessionId}/reports")
    public Response getAgentReports(@PathParam("sessionId") UUID sessionId) {
        List<AgentReport> reports = AgentReport.findBySessionId(sessionId);
        List<AgentReportResponseDto> dtos = reports.stream().map(r -> {
            AgentReportResponseDto dto = new AgentReportResponseDto();
            dto.agentName  = r.agentName;
            dto.rawOutput  = r.rawOutput;
            dto.createdAt  = r.createdAt;
            return dto;
        }).toList();
        return Response.ok(dtos).build();
    }
}

