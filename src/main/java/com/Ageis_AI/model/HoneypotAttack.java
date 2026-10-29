package com.Ageis_AI.model;

import com.Ageis_AI.model.enums.Severity;
import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;
import java.util.UUID;

@Entity
@Table(name = "honeypot_attacks", indexes = {
        @Index(name = "idx_hp_attack_ip", columnList = "attacker_ip"),
        @Index(name = "idx_hp_attack_time", columnList = "attack_time")
})
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class HoneypotAttack {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "honeypot_id", nullable = false)
    private Honeypot honeypot;

    @Column(name = "attacker_ip", nullable = false, length = 45)
    private String attackerIp;

    @Column(name = "attacker_port")
    private Integer attackerPort;

    @Column(name = "command_executed", columnDefinition = "TEXT")
    private String commandExecuted;

    @Column(name = "payload", columnDefinition = "TEXT")
    private String payload;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    @Builder.Default
    private Severity severity = Severity.HIGH;

    @Column(name = "threat_created")
    @Builder.Default
    private Boolean threatCreated = false;

    @CreationTimestamp
    @Column(name = "attack_time", updatable = false)
    private LocalDateTime attackTime;
}