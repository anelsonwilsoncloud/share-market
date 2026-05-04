package com.sharemarket.model;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.*;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Top-level record for each user analysis request.
 * Lifecycle: PENDING → PROCESSING → COMPLETED | FAILED
 */
@Entity
@Table(name = "analysis_sessions")
public class AnalysisSession extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    @Column(name = "id", updatable = false, nullable = false)
    public UUID id;

    @Enumerated(EnumType.STRING)
    @Column(name = "action", nullable = false, length = 4)
    public ActionType action;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, length = 20)
    public SessionStatus status = SessionStatus.PENDING;

    @Column(name = "created_at", nullable = false)
    public OffsetDateTime createdAt = OffsetDateTime.now();

    @Column(name = "completed_at")
    public OffsetDateTime completedAt;

    @Column(name = "error_message", columnDefinition = "TEXT")
    public String errorMessage;

    @OneToMany(mappedBy = "session", cascade = CascadeType.ALL, fetch = FetchType.LAZY, orphanRemoval = true)
    public List<Ticker> tickers = new ArrayList<>();

    @OneToMany(mappedBy = "session", cascade = CascadeType.ALL, fetch = FetchType.LAZY, orphanRemoval = true)
    public List<AgentReport> agentReports = new ArrayList<>();

    @OneToMany(mappedBy = "session", cascade = CascadeType.ALL, fetch = FetchType.LAZY, orphanRemoval = true)
    public List<TickerRecommendation> recommendations = new ArrayList<>();

    // ── Panache finder methods ──────────────────────────────────────────────────

    public static List<AnalysisSession> findByStatus(SessionStatus status) {
        return list("status", status);
    }

    public static AnalysisSession findByIdOrThrow(UUID id) {
        AnalysisSession session = findById(id);
        if (session == null) {
            throw new jakarta.ws.rs.NotFoundException("Session not found: " + id);
        }
        return session;
    }
}

