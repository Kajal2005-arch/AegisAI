package com.Ageis_AI;

import com.Ageis_AI.dto.response.NetworkEventDto;
import com.Ageis_AI.dto.response.ThreatDto;
import com.Ageis_AI.model.Threat;
import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.model.enums.ThreatType;
import com.Ageis_AI.repository.ThreatRepository;
import com.Ageis_AI.service.KafkaProducerService;
import com.Ageis_AI.service.impl.ThreatDetectionServiceImpl;
import com.Ageis_AI.websocket.WebSocketEventPublisher;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDateTime;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class ThreatDetectionServiceTest {

    @Mock
    private ThreatRepository threatRepository;

    @Mock
    private KafkaProducerService kafkaProducerService;

    @Mock
    private WebSocketEventPublisher webSocketEventPublisher;

    @InjectMocks
    private ThreatDetectionServiceImpl threatDetectionService;

    @BeforeEach
    void setUp() {
        lenient().when(threatRepository.save(any(Threat.class))).thenAnswer(invocation -> {
            Threat t = invocation.getArgument(0);
            t.setId(UUID.randomUUID());
            return t;
        });
    }

    @Test
    void testSuspiciousPortDetection() {
        NetworkEventDto event = NetworkEventDto.builder()
                .id(UUID.randomUUID())
                .sourceIp("198.51.100.77")
                .destinationIp("192.168.1.10")
                .destinationPort(4444) // Known Metasploit/Meterpreter port
                .protocol("TCP")
                .packetSize(128)
                .capturedAt(LocalDateTime.now())
                .build();

        threatDetectionService.analyzeNetworkEvent(event);

        verify(threatRepository, times(1)).save(argThat(threat ->
                threat.getThreatType() == ThreatType.SUSPICIOUS_PORT &&
                threat.getSeverity() == Severity.HIGH &&
                "198.51.100.77".equals(threat.getSourceIp())
        ));
    }

    @Test
    void testPortScanDetection() {
        String attackerIp = "203.0.113.88";

        // Probe 5 unique ports
        for (int port = 100; port <= 105; port++) {
            NetworkEventDto event = NetworkEventDto.builder()
                    .id(UUID.randomUUID())
                    .sourceIp(attackerIp)
                    .destinationIp("192.168.1.50")
                    .destinationPort(port)
                    .protocol("TCP")
                    .packetSize(64)
                    .capturedAt(LocalDateTime.now())
                    .build();
            threatDetectionService.analyzeNetworkEvent(event);
        }

        verify(threatRepository, atLeastOnce()).save(argThat(threat ->
                threat.getThreatType() == ThreatType.PORT_SCAN &&
                attackerIp.equals(threat.getSourceIp())
        ));
    }
}