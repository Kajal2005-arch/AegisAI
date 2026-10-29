package com.Ageis_AI;

import com.Ageis_AI.dto.request.IncidentCreateRequest;
import com.Ageis_AI.dto.response.IncidentDto;
import com.Ageis_AI.model.Incident;
import com.Ageis_AI.model.enums.IncidentStatus;
import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.repository.IncidentRepository;
import com.Ageis_AI.repository.ThreatRepository;
import com.Ageis_AI.repository.UserRepository;
import com.Ageis_AI.service.KafkaProducerService;
import com.Ageis_AI.service.impl.IncidentServiceImpl;
import com.Ageis_AI.websocket.WebSocketEventPublisher;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDateTime;
import java.util.Optional;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class IncidentServiceTest {

    @Mock
    private IncidentRepository incidentRepository;

    @Mock
    private ThreatRepository threatRepository;

    @Mock
    private UserRepository userRepository;

    @Mock
    private KafkaProducerService kafkaProducerService;

    @Mock
    private WebSocketEventPublisher webSocketEventPublisher;

    @InjectMocks
    private IncidentServiceImpl incidentService;

    @Test
    void testCreateIncident() {
        IncidentCreateRequest req = new IncidentCreateRequest();
        req.setTitle("Suspicious Data Exfiltration");
        req.setDescription("Outbound traffic volume spiked over 500MB");
        req.setSeverity(Severity.CRITICAL);
        req.setSourceIp("192.168.1.105");

        when(incidentRepository.save(any(Incident.class))).thenAnswer(i -> {
            Incident inc = i.getArgument(0);
            inc.setId(UUID.randomUUID());
            inc.setCreatedAt(LocalDateTime.now());
            return inc;
        });

        IncidentDto result = incidentService.createIncident(req);

        assertNotNull(result);
        assertEquals("Suspicious Data Exfiltration", result.getTitle());
        assertEquals(Severity.CRITICAL, result.getSeverity());
        assertEquals(IncidentStatus.OPEN, result.getStatus());
        verify(kafkaProducerService, times(1)).sendIncidentEvent(any());
        verify(webSocketEventPublisher, times(1)).publishIncidentEvent(any());
    }

    @Test
    void testUpdateStatusToResolved() {
        UUID id = UUID.randomUUID();
        Incident incident = Incident.builder()
                .id(id)
                .title("Test Incident")
                .description("Test Description")
                .severity(Severity.MEDIUM)
                .status(IncidentStatus.INVESTIGATING)
                .build();

        when(incidentRepository.findById(id)).thenReturn(Optional.of(incident));
        when(incidentRepository.save(any(Incident.class))).thenAnswer(i -> i.getArgument(0));

        IncidentDto result = incidentService.resolveIncident(id, "Blocked rogue source IP on firewall.");

        assertEquals(IncidentStatus.RESOLVED, result.getStatus());
        assertEquals("Blocked rogue source IP on firewall.", result.getResolutionNotes());
        assertNotNull(result.getResolvedAt());
    }
}