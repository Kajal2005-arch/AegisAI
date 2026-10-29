package com.Ageis_AI.dto.request;

import com.Ageis_AI.model.enums.IncidentStatus;
import com.Ageis_AI.model.enums.Severity;
import lombok.Data;

import java.util.UUID;

@Data
public class IncidentUpdateRequest {
    private String title;
    private String description;
    private Severity severity;
    private IncidentStatus status;
    private UUID assignedAnalystId;
    private String resolutionNotes;
}