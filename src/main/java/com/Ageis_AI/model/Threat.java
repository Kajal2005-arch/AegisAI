package com.Ageis_AI.model;

import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.model.enums.ThreatType;
import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;
import java.util.UUID;

@Entity
@Table(name = "threats", indexes = {
        @Index(name = "idx_threats_type", columnList = "threat_type"),
        @Index(name = "idx_threats_severity", columnList = "severity"),
        @Index(name = "idx_threats_src_ip", columnList = "source_ip"),
        @Index(name = "idx_threats_detected_at", columnList = "detected_at")
})
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Threat {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Enumerated(EnumType.STRING)
    @Column(name = "threat_type", nullable = false, length = 40)
    private ThreatType threatType;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private Severity severity;

    @Column(name = "source_ip", nullable = false, length = 45)
    private String sourceIp;

    @Column(name = "destination_ip", length = 45)
    private String destinationIp;

    @Column(length = 20)
    private String protocol;

    @Column(columnDefinition = "TEXT", nullable = false)
    private String description;

    @Column(nullable = false, length = 30)
    @Builder.Default
    private String status = "DETECTED";

    @Column(name = "detection_source", length = 50)
    @Builder.Default
    private String detectionSource = "RULE_ENGINE";

    @Column(name = "raw_payload", columnDefinition = "TEXT")
    private String rawPayload;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "network_event_id")
    private NetworkEvent networkEvent;

    @CreationTimestamp
    @Column(name = "detected_at", updatable = false)
    private LocalDateTime detectedAt;
}