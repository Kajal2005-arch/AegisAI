package com.Ageis_AI.dto.response;

import com.Ageis_AI.model.enums.HoneypotType;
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
public class HoneypotAttackDto {
    private UUID id;
    private UUID honeypotId;
    private String honeypotName;
    private HoneypotType honeypotType;
    private String attackerIp;
    private Integer attackerPort;
    private String commandExecuted;
    private String payload;
    private Severity severity;
    private Boolean threatCreated;
    private LocalDateTime attackTime;
}