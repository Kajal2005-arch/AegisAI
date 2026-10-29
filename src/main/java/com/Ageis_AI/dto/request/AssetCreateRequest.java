package com.Ageis_AI.dto.request;

import com.Ageis_AI.model.enums.Severity;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
public class AssetCreateRequest {
    @NotBlank(message = "Asset name is required")
    private String name;

    @NotBlank(message = "IP address is required")
    private String ipAddress;

    private String hostname;
    private String os;
    private String assetType;
    private Severity criticality;
}