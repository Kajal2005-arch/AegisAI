package com.Ageis_AI.model;

import com.Ageis_AI.model.enums.HoneypotStatus;
import com.Ageis_AI.model.enums.HoneypotType;
import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;
import java.util.UUID;

@Entity
@Table(name = "honeypots", indexes = {
        @Index(name = "idx_honeypots_type", columnList = "type"),
        @Index(name = "idx_honeypots_status", columnList = "status")
})
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Honeypot {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(nullable = false, length = 100)
    private String name;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private HoneypotType type;

    @Column(name = "ip_address", length = 45)
    @Builder.Default
    private String ipAddress = "127.0.0.1";

    @Column(nullable = false)
    private Integer port;

    @Column(name = "docker_container_id", length = 100)
    private String dockerContainerId;

    @Column(name = "docker_image", length = 150)
    private String dockerImage;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    @Builder.Default
    private HoneypotStatus status = HoneypotStatus.ACTIVE;

    @Column(name = "total_attacks")
    @Builder.Default
    private Long totalAttacks = 0L;

    @Column(name = "last_attack_at")
    private LocalDateTime lastAttackAt;

    @CreationTimestamp
    @Column(name = "deployed_at", updatable = false)
    private LocalDateTime deployedAt;
}