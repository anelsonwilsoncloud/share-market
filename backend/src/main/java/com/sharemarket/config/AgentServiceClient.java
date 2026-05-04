package com.sharemarket.config;

import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import org.eclipse.microprofile.rest.client.inject.RegisterRestClient;
import com.sharemarket.dto.AgentAnalysisRequestDto;

/**
 * Quarkus REST Client interface for the Python FastAPI agent-service.
 * Bound to "agent-service" key in application.properties:
 *   quarkus.rest-client.agent-service.url=http://localhost:8000
 */
@RegisterRestClient(configKey = "agent-service")
@Path("/")
public interface AgentServiceClient {

    @POST
    @Path("/analyze")
    @Consumes(MediaType.APPLICATION_JSON)
    @Produces(MediaType.APPLICATION_JSON)
    Response triggerAnalysis(AgentAnalysisRequestDto request);
}

