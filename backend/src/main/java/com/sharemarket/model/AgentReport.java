package com.sharemarket.model;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.*;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.UUID;

@Entity
@Table(name = "agent_reports")
public class AgentReport extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    @Column(name = "id", updatable = false, nullable = false)
    public UUID id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "session_id", nullable = false)
    public AnalysisSession session;

    @Column(name = "agent_name", nullable = false, length = 100)
    public String agentName;

    @Column(name = "raw_output", nullable = false, columnDefinition = "TEXT")
    public String rawOutput;

    @Column(name = "created_at", nullable = false)
    public OffsetDateTime createdAt = OffsetDateTime.now();

    public static List<AgentReport> findBySessionId(UUID sessionId) {
        return list("session.id", sessionId);
    }
}

