package com.Ageis_AI.service;

import com.Ageis_AI.dto.request.IncidentCreateRequest;
import com.Ageis_AI.dto.request.IncidentUpdateRequest;
import com.Ageis_AI.dto.response.IncidentDto;
import com.Ageis_AI.model.Threat;
import com.Ageis_AI.model.enums.IncidentStatus;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.List;
import java.util.UUID;

public interface IncidentService {
    IncidentDto createIncident(IncidentCreateRequest request);
    IncidentDto createAutoIncident(Threat threat);
    IncidentDto updateIncident(UUID id, IncidentUpdateRequest request);
    IncidentDto updateStatus(UUID id, IncidentStatus status);
    IncidentDto assignAnalyst(UUID id, UUID analystId);
    IncidentDto resolveIncident(UUID id, String resolutionNotes);
    Page<IncidentDto> getIncidents(Pageable pageable);
    List<IncidentDto> getRecentIncidents();
    IncidentDto getIncidentById(UUID id);
}