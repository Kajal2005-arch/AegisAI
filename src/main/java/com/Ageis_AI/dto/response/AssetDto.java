package com.Ageis_AI.dto.response;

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
public class AssetDto {
    private UUID id;
    private String name;
    private String ipAddress;
    private String hostname;
    private String os;
    private String assetType;
    private Severity criticality;
    private LocalDateTime createdAt;
}