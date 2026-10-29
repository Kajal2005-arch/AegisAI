package com.Ageis_AI.service;

import com.Ageis_AI.dto.request.ReportGenerateRequest;
import com.Ageis_AI.dto.response.ReportDto;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.UUID;

public interface ReportService {
    ReportDto generateReport(ReportGenerateRequest request, String username);
    Page<ReportDto> getReports(Pageable pageable);
    ReportDto getReportById(UUID id);
    String exportReportContent(UUID id);
}