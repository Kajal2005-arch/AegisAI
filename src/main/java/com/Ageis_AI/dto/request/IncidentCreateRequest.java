package com.Ageis_AI.dto.request;

import com.Ageis_AI.model.enums.Severity;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

import java.util.UUID;

@Data
public class IncidentCreateRequest {
    @NotBlank(message = "Title is required")
    private String title;

    @NotBlank(message = "Description is required")
    private String description;

    @NotNull(message = "Severity is required")
    private Severity severity;

    private String sourceIp;
    private UUID relatedThreatId;
    private UUID assignedAnalystId;
}