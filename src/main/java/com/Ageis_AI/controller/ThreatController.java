package com.Ageis_AI.controller;

import com.Ageis_AI.dto.response.ApiResponse;
import com.Ageis_AI.dto.response.ThreatDto;
import com.Ageis_AI.service.ThreatDetectionService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/api/v1/threats")
@RequiredArgsConstructor
public class ThreatController {

    private final ThreatDetectionService threatDetectionService;

    @GetMapping
    public ResponseEntity<ApiResponse<Page<ThreatDto>>> getThreats(
            @PageableDefault(size = 20, sort = "detectedAt", direction = Sort.Direction.DESC) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.ok(threatDetectionService.getThreats(pageable)));
    }

    @GetMapping("/recent")
    public ResponseEntity<ApiResponse<List<ThreatDto>>> getRecentThreats() {
        return ResponseEntity.ok(ApiResponse.ok(threatDetectionService.getRecentThreats()));
    }

    @GetMapping("/{id}")
    public ResponseEntity<ApiResponse<ThreatDto>> getThreatById(@PathVariable UUID id) {
        return ResponseEntity.ok(ApiResponse.ok(threatDetectionService.getThreatById(id)));
    }

    @GetMapping("/analytics")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getAnalytics() {
        return ResponseEntity.ok(ApiResponse.ok(threatDetectionService.getThreatAnalytics()));
    }

    @GetMapping("/analyze-ip/{ip}")
    public ResponseEntity<ApiResponse<Map<String, Object>>> analyzeIp(@PathVariable String ip) {
        return ResponseEntity.ok(ApiResponse.ok(threatDetectionService.analyzeIp(ip)));
    }
}