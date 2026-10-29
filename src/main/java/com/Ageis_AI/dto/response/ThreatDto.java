package com.Ageis_AI.dto.response;

import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.model.enums.ThreatType;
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
public class ThreatDto {
    private UUID id;
    private ThreatType threatType;
    private Severity severity;
    private String sourceIp;
    private String destinationIp;
    private String protocol;
    private String description;
    private String status;
    private String detectionSource;
    private LocalDateTime detectedAt;
}