package com.Ageis_AI.controller;

import com.Ageis_AI.dto.request.ReportGenerateRequest;
import com.Ageis_AI.dto.response.ApiResponse;
import com.Ageis_AI.dto.response.ReportDto;
import com.Ageis_AI.service.ReportService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

@RestController
@RequestMapping("/api/v1/reports")
@RequiredArgsConstructor
public class ReportController {

    private final ReportService reportService;

    @GetMapping
    public ResponseEntity<ApiResponse<Page<ReportDto>>> getReports(
            @PageableDefault(size = 20, sort = "generatedAt", direction = Sort.Direction.DESC) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.ok(reportService.getReports(pageable)));
    }

    @GetMapping("/{id}")
    public ResponseEntity<ApiResponse<ReportDto>> getReportById(@PathVariable UUID id) {
        return ResponseEntity.ok(ApiResponse.ok(reportService.getReportById(id)));
    }

    @PostMapping("/generate")
    public ResponseEntity<ApiResponse<ReportDto>> generateReport(@Valid @RequestBody ReportGenerateRequest request) {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        String username = auth != null ? auth.getName() : null;
        return ResponseEntity.ok(ApiResponse.ok("Report generated successfully", reportService.generateReport(request, username)));
    }

    @GetMapping("/{id}/export")
    public ResponseEntity<String> exportReport(@PathVariable UUID id) {
        String content = reportService.exportReportContent(id);
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"report-" + id + ".json\"")
                .contentType(MediaType.APPLICATION_JSON)
                .body(content);
    }
}