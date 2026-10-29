package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.request.IncidentCreateRequest;
import com.Ageis_AI.dto.request.IncidentUpdateRequest;
import com.Ageis_AI.dto.response.IncidentDto;
import com.Ageis_AI.exception.ResourceNotFoundException;
import com.Ageis_AI.model.Incident;
import com.Ageis_AI.model.Threat;
import com.Ageis_AI.model.User;
import com.Ageis_AI.model.enums.IncidentStatus;
import com.Ageis_AI.repository.IncidentRepository;
import com.Ageis_AI.repository.ThreatRepository;
import com.Ageis_AI.repository.UserRepository;
import com.Ageis_AI.service.IncidentService;
import com.Ageis_AI.service.KafkaProducerService;
import com.Ageis_AI.websocket.WebSocketEventPublisher;
import lombok.RequiredArgsConstructor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class IncidentServiceImpl implements IncidentService {

    private static final Logger logger = LoggerFactory.getLogger(IncidentServiceImpl.class);

    private final IncidentRepository incidentRepository;
    private final ThreatRepository threatRepository;
    private final UserRepository userRepository;
    private final KafkaProducerService kafkaProducerService;
    private final WebSocketEventPublisher webSocketEventPublisher;

    @Override
    @Transactional
    public IncidentDto createIncident(IncidentCreateRequest request) {
        User analyst = null;
        if (request.getAssignedAnalystId() != null) {
            analyst = userRepository.findById(request.getAssignedAnalystId()).orElse(null);
        }

        Threat threat = null;
        if (request.getRelatedThreatId() != null) {
            threat = threatRepository.findById(request.getRelatedThreatId()).orElse(null);
        }

        Incident incident = Incident.builder()
                .title(request.getTitle())
                .description(request.getDescription())
                .severity(request.getSeverity())
                .status(IncidentStatus.OPEN)
                .sourceIp(request.getSourceIp())
                .assignedAnalyst(analyst)
                .relatedThreat(threat)
                .build();

        incident = incidentRepository.save(incident);
        IncidentDto dto = mapToDto(incident);

        kafkaProducerService.sendIncidentEvent(dto);
        webSocketEventPublisher.publishIncidentEvent(dto);

        logger.info("Created Incident: {} (Severity: {})", incident.getTitle(), incident.getSeverity());
        return dto;
    }

    @Override
    @Transactional
    public IncidentDto createAutoIncident(Threat threat) {
        Incident incident = Incident.builder()
                .title(String.format("Auto-Generated: %s from %s", threat.getThreatType(), threat.getSourceIp()))
                .description(String.format("Automated incident trigger for %s threat detected by %s. Details: %s",
                        threat.getSeverity(), threat.getDetectionSource(), threat.getDescription()))
                .severity(threat.getSeverity())
                .status(IncidentStatus.OPEN)
                .sourceIp(threat.getSourceIp())
                .relatedThreat(threat)
                .build();

        incident = incidentRepository.save(incident);
        IncidentDto dto = mapToDto(incident);

        kafkaProducerService.sendIncidentEvent(dto);
        webSocketEventPublisher.publishIncidentEvent(dto);

        logger.info("Auto-created Incident #{} for Threat #{}", incident.getId(), threat.getId());
        return dto;
    }

    @Override
    @Transactional
    public IncidentDto updateIncident(UUID id, IncidentUpdateRequest request) {
        Incident incident = incidentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Incident not found with ID: " + id));

        if (request.getTitle() != null) incident.setTitle(request.getTitle());
        if (request.getDescription() != null) incident.setDescription(request.getDescription());
        if (request.getSeverity() != null) incident.setSeverity(request.getSeverity());
        if (request.getStatus() != null) incident.setStatus(request.getStatus());
        if (request.getResolutionNotes() != null) incident.setResolutionNotes(request.getResolutionNotes());

        if (request.getAssignedAnalystId() != null) {
            User analyst = userRepository.findById(request.getAssignedAnalystId())
                    .orElseThrow(() -> new ResourceNotFoundException("Analyst not found with ID: " + request.getAssignedAnalystId()));
            incident.setAssignedAnalyst(analyst);
        }

        if (incident.getStatus() == IncidentStatus.RESOLVED || incident.getStatus() == IncidentStatus.CLOSED) {
            if (incident.getResolvedAt() == null) {
                incident.setResolvedAt(LocalDateTime.now());
            }
        }

        incident = incidentRepository.save(incident);
        IncidentDto dto = mapToDto(incident);

        kafkaProducerService.sendIncidentEvent(dto);
        webSocketEventPublisher.publishIncidentEvent(dto);
        return dto;
    }

    @Override
    @Transactional
    public IncidentDto updateStatus(UUID id, IncidentStatus status) {
        Incident incident = incidentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Incident not found with ID: " + id));

        incident.setStatus(status);
        if (status == IncidentStatus.RESOLVED || status == IncidentStatus.CLOSED) {
            incident.setResolvedAt(LocalDateTime.now());
        }

        incident = incidentRepository.save(incident);
        IncidentDto dto = mapToDto(incident);

        kafkaProducerService.sendIncidentEvent(dto);
        webSocketEventPublisher.publishIncidentEvent(dto);
        return dto;
    }

    @Override
    @Transactional
    public IncidentDto assignAnalyst(UUID id, UUID analystId) {
        Incident incident = incidentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Incident not found with ID: " + id));

        User analyst = userRepository.findById(analystId)
                .orElseThrow(() -> new ResourceNotFoundException("User not found with ID: " + analystId));

        incident.setAssignedAnalyst(analyst);
        if (incident.getStatus() == IncidentStatus.OPEN) {
            incident.setStatus(IncidentStatus.INVESTIGATING);
        }

        incident = incidentRepository.save(incident);
        IncidentDto dto = mapToDto(incident);

        kafkaProducerService.sendIncidentEvent(dto);
        webSocketEventPublisher.publishIncidentEvent(dto);
        return dto;
    }

    @Override
    @Transactional
    public IncidentDto resolveIncident(UUID id, String resolutionNotes) {
        Incident incident = incidentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Incident not found with ID: " + id));

        incident.setStatus(IncidentStatus.RESOLVED);
        incident.setResolutionNotes(resolutionNotes);
        incident.setResolvedAt(LocalDateTime.now());

        incident = incidentRepository.save(incident);
        IncidentDto dto = mapToDto(incident);

        kafkaProducerService.sendIncidentEvent(dto);
        webSocketEventPublisher.publishIncidentEvent(dto);
        return dto;
    }

    @Override
    @Transactional(readOnly = true)
    public Page<IncidentDto> getIncidents(Pageable pageable) {
        return incidentRepository.findAllByOrderByCreatedAtDesc(pageable).map(this::mapToDto);
    }

    @Override
    @Transactional(readOnly = true)
    public List<IncidentDto> getRecentIncidents() {
        return incidentRepository.findTop20ByOrderByCreatedAtDesc().stream().map(this::mapToDto).toList();
    }

    @Override
    @Transactional(readOnly = true)
    public IncidentDto getIncidentById(UUID id) {
        Incident incident = incidentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Incident not found with ID: " + id));
        return mapToDto(incident);
    }

    private IncidentDto mapToDto(Incident entity) {
        return IncidentDto.builder()
                .id(entity.getId())
                .title(entity.getTitle())
                .description(entity.getDescription())
                .severity(entity.getSeverity())
                .status(entity.getStatus())
                .sourceIp(entity.getSourceIp())
                .assignedAnalystName(entity.getAssignedAnalyst() != null ? entity.getAssignedAnalyst().getUsername() : "Unassigned")
                .assignedAnalystId(entity.getAssignedAnalyst() != null ? entity.getAssignedAnalyst().getId() : null)
                .relatedThreatId(entity.getRelatedThreat() != null ? entity.getRelatedThreat().getId() : null)
                .resolutionNotes(entity.getResolutionNotes())
                .createdAt(entity.getCreatedAt())
                .updatedAt(entity.getUpdatedAt())
                .resolvedAt(entity.getResolvedAt())
                .build();
    }
}