package com.sharemarket.model;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.UUID;

@Entity
@Table(name = "ticker_recommendations")
public class TickerRecommendation extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    @Column(name = "id", updatable = false, nullable = false)
    public UUID id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "session_id", nullable = false)
    public AnalysisSession session;

    @Column(name = "symbol", nullable = false, length = 20)
    public String symbol;

    @Column(name = "recommendation", nullable = false, length = 10)
    public String recommendation; // BUY, SELL, HOLD

    @Column(name = "confidence_score", nullable = false, precision = 5, scale = 2)
    public BigDecimal confidenceScore;

    @Column(name = "rationale", nullable = false, columnDefinition = "TEXT")
    public String rationale;

    @Column(name = "current_price", length = 20)
    public String currentPrice;

    @Column(name = "target_price", length = 20)
    public String targetPrice;

    @Column(name = "risk_level", length = 10)
    public String riskLevel; // LOW, MEDIUM, HIGH

    @Column(name = "created_at", nullable = false)
    public OffsetDateTime createdAt = OffsetDateTime.now();

    public static List<TickerRecommendation> findBySessionId(UUID sessionId) {
        return list("session.id", sessionId);
    }
}

