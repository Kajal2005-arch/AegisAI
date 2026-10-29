package com.Ageis_AI.controller;

import com.Ageis_AI.dto.request.IncidentCreateRequest;
import com.Ageis_AI.dto.request.IncidentUpdateRequest;
import com.Ageis_AI.dto.response.ApiResponse;
import com.Ageis_AI.dto.response.IncidentDto;
import com.Ageis_AI.model.enums.IncidentStatus;
import com.Ageis_AI.service.IncidentService;
import jakarta.validation.Valid;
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
@RequestMapping("/api/v1/incidents")
@RequiredArgsConstructor
public class IncidentController {

    private final IncidentService incidentService;

    @GetMapping
    public ResponseEntity<ApiResponse<Page<IncidentDto>>> getIncidents(
            @PageableDefault(size = 20, sort = "createdAt", direction = Sort.Direction.DESC) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.ok(incidentService.getIncidents(pageable)));
    }

    @GetMapping("/recent")
    public ResponseEntity<ApiResponse<List<IncidentDto>>> getRecentIncidents() {
        return ResponseEntity.ok(ApiResponse.ok(incidentService.getRecentIncidents()));
    }

    @GetMapping("/{id}")
    public ResponseEntity<ApiResponse<IncidentDto>> getIncidentById(@PathVariable UUID id) {
        return ResponseEntity.ok(ApiResponse.ok(incidentService.getIncidentById(id)));
    }

    @PostMapping
    public ResponseEntity<ApiResponse<IncidentDto>> createIncident(@Valid @RequestBody IncidentCreateRequest request) {
        return ResponseEntity.ok(ApiResponse.ok("Incident created successfully", incidentService.createIncident(request)));
    }

    @PutMapping("/{id}")
    public ResponseEntity<ApiResponse<IncidentDto>> updateIncident(
            @PathVariable UUID id,
            @RequestBody IncidentUpdateRequest request) {
        return ResponseEntity.ok(ApiResponse.ok("Incident updated successfully", incidentService.updateIncident(id, request)));
    }

    @PatchMapping("/{id}/status")
    public ResponseEntity<ApiResponse<IncidentDto>> updateStatus(
            @PathVariable UUID id,
            @RequestBody Map<String, String> statusBody) {
        IncidentStatus status = IncidentStatus.valueOf(statusBody.get("status"));
        return ResponseEntity.ok(ApiResponse.ok("Incident status updated", incidentService.updateStatus(id, status)));
    }

    @PatchMapping("/{id}/assign/{analystId}")
    public ResponseEntity<ApiResponse<IncidentDto>> assignAnalyst(
            @PathVariable UUID id,
            @PathVariable UUID analystId) {
        return ResponseEntity.ok(ApiResponse.ok("Analyst assigned successfully", incidentService.assignAnalyst(id, analystId)));
    }

    @PatchMapping("/{id}/resolve")
    public ResponseEntity<ApiResponse<IncidentDto>> resolveIncident(
            @PathVariable UUID id,
            @RequestBody Map<String, String> body) {
        String notes = body.getOrDefault("resolutionNotes", "Resolved by SOC Analyst.");
        return ResponseEntity.ok(ApiResponse.ok("Incident resolved successfully", incidentService.resolveIncident(id, notes)));
    }
}