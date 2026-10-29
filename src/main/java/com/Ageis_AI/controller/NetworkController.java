package com.Ageis_AI.controller;

import com.Ageis_AI.dto.response.ApiResponse;
import com.Ageis_AI.dto.response.NetworkEventDto;
import com.Ageis_AI.service.NetworkMonitoringService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/network")
@RequiredArgsConstructor
public class NetworkController {

    private final NetworkMonitoringService networkMonitoringService;

    @GetMapping("/status")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getStatus() {
        return ResponseEntity.ok(ApiResponse.ok(networkMonitoringService.getStatus()));
    }

    @PostMapping("/start")
    public ResponseEntity<ApiResponse<String>> startCapture() {
        networkMonitoringService.startCapture();
        return ResponseEntity.ok(ApiResponse.ok("Network monitoring started successfully", "RUNNING"));
    }

    @PostMapping("/stop")
    public ResponseEntity<ApiResponse<String>> stopCapture() {
        networkMonitoringService.stopCapture();
        return ResponseEntity.ok(ApiResponse.ok("Network monitoring stopped successfully", "STOPPED"));
    }

    @GetMapping("/events")
    public ResponseEntity<ApiResponse<Page<NetworkEventDto>>> getEvents(
            @PageableDefault(size = 20, sort = "capturedAt", direction = Sort.Direction.DESC) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.ok(networkMonitoringService.getRecentEvents(pageable)));
    }

    @GetMapping("/events/recent")
    public ResponseEntity<ApiResponse<List<NetworkEventDto>>> getRecentEvents() {
        return ResponseEntity.ok(ApiResponse.ok(networkMonitoringService.getRecentEvents()));
    }

    @PostMapping("/simulate")
    public ResponseEntity<ApiResponse<String>> triggerSimulation(
            @RequestParam(defaultValue = "20") int count,
            @RequestParam(defaultValue = "true") boolean includeAttack) {
        networkMonitoringService.triggerSimulationBurst(count, includeAttack);
        return ResponseEntity.ok(ApiResponse.ok(String.format("Generated %d simulated packets (attack simulation: %s)", count, includeAttack), "COMPLETED"));
    }
}