package com.Ageis_AI.dto.response;

import com.Ageis_AI.model.enums.ReportType;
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
public class ReportDto {
    private UUID id;
    private String title;
    private ReportType reportType;
    private String summary;
    private String parametersJson;
    private String contentData;
    private String generatedByName;
    private LocalDateTime generatedAt;
}