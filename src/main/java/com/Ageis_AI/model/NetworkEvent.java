package com.Ageis_AI.model;

import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;
import java.util.UUID;

@Entity
@Table(name = "network_events", indexes = {
        @Index(name = "idx_net_src_ip", columnList = "source_ip"),
        @Index(name = "idx_net_dst_ip", columnList = "destination_ip"),
        @Index(name = "idx_net_captured_at", columnList = "captured_at")
})
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class NetworkEvent {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "source_ip", nullable = false, length = 45)
    private String sourceIp;

    @Column(name = "destination_ip", nullable = false, length = 45)
    private String destinationIp;

    @Column(name = "source_port")
    private Integer sourcePort;

    @Column(name = "destination_port")
    private Integer destinationPort;

    @Column(nullable = false, length = 20)
    private String protocol;

    @Column(name = "packet_size", nullable = false)
    private Integer packetSize;

    @Column(length = 50)
    private String flags;

    @Column(name = "interface_name", length = 50)
    private String interfaceName;

    @Column(length = 30)
    private String status;

    @CreationTimestamp
    @Column(name = "captured_at", updatable = false)
    private LocalDateTime capturedAt;
}