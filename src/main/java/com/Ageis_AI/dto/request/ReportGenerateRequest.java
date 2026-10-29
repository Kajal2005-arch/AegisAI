package com.Ageis_AI.dto.request;

import com.Ageis_AI.model.enums.ReportType;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class ReportGenerateRequest {
    private String title;

    @NotNull(message = "Report type is required")
    private ReportType reportType;

    private String startDate;
    private String endDate;
    private String filterSeverity;
    private String format; // JSON or CSV
}