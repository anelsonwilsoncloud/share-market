package com.sharemarket.controller;

import com.sharemarket.dto.AgentResultCallbackDto;
import com.sharemarket.service.AnalysisService;
import jakarta.inject.Inject;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import org.jboss.logging.Logger;

import java.util.UUID;

/**
 * Internal endpoint — called by the Python agent-service after analysis is complete.
 * Should NOT be exposed publicly (configure network/firewall rules in production).
 */
@Path("/internal")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class InternalController {

    private static final Logger LOG = Logger.getLogger(InternalController.class);

    @Inject
    AnalysisService analysisService;

    /**
     * POST /internal/sessions/{sessionId}/result
     * Receives the completed analysis from the Python agent-service.
     */
    @POST
    @Path("/sessions/{sessionId}/result")
    public Response receiveAgentResult(
            @PathParam("sessionId") UUID sessionId,
            AgentResultCallbackDto callback) {

        LOG.infof("Received agent callback for session %s, success=%b", sessionId, callback.success);
        analysisService.processAgentCallback(sessionId, callback);
        return Response.ok().build();
    }
}

