package com.Ageis_AI.dto.request;

import com.Ageis_AI.model.enums.HoneypotType;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class HoneypotDeployRequest {
    @NotBlank(message = "Name is required")
    private String name;

    @NotNull(message = "Honeypot type is required")
    private HoneypotType type;

    private String ipAddress;

    @NotNull(message = "Port is required")
    private Integer port;

    private String dockerImage;
}