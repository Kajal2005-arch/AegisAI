package com.Ageis_AI.dto.response;

import com.Ageis_AI.model.enums.IncidentStatus;
import com.Ageis_AI.model.enums.Severity;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.UUID;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class IncidentDto {
    private UUID id;
    private String title;
    private String description;
    private Severity severity;
    private IncidentStatus status;
    private String sourceIp;
    private String assignedAnalystName;
    private UUID assignedAnalystId;
    private UUID relatedThreatId;
    private String resolutionNotes;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
    private LocalDateTime resolvedAt;
}