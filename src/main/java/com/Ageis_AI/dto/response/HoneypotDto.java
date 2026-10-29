package com.Ageis_AI.dto.response;

import com.Ageis_AI.model.enums.HoneypotStatus;
import com.Ageis_AI.model.enums.HoneypotType;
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
public class HoneypotDto {
    private UUID id;
    private String name;
    private HoneypotType type;
    private String ipAddress;
    private Integer port;
    private String dockerContainerId;
    private String dockerImage;
    private HoneypotStatus status;
    private Long totalAttacks;
    private LocalDateTime lastAttackAt;
    private LocalDateTime deployedAt;
}