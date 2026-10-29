package com.Ageis_AI.controller;

import com.Ageis_AI.dto.request.HoneypotDeployRequest;
import com.Ageis_AI.dto.response.ApiResponse;
import com.Ageis_AI.dto.response.HoneypotAttackDto;
import com.Ageis_AI.dto.response.HoneypotDto;
import com.Ageis_AI.service.HoneypotService;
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
@RequestMapping("/api/v1/honeypots")
@RequiredArgsConstructor
public class HoneypotController {

    private final HoneypotService honeypotService;

    @GetMapping
    public ResponseEntity<ApiResponse<List<HoneypotDto>>> getAllHoneypots() {
        return ResponseEntity.ok(ApiResponse.ok(honeypotService.getAllHoneypots()));
    }

    @GetMapping("/{id}")
    public ResponseEntity<ApiResponse<HoneypotDto>> getHoneypotById(@PathVariable UUID id) {
        return ResponseEntity.ok(ApiResponse.ok(honeypotService.getHoneypotById(id)));
    }

    @PostMapping("/deploy")
    public ResponseEntity<ApiResponse<HoneypotDto>> deployHoneypot(@Valid @RequestBody HoneypotDeployRequest request) {
        return ResponseEntity.ok(ApiResponse.ok("Honeypot deployed successfully", honeypotService.deployHoneypot(request)));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<ApiResponse<String>> stopHoneypot(@PathVariable UUID id) {
        honeypotService.stopHoneypot(id);
        return ResponseEntity.ok(ApiResponse.ok("Honeypot stopped successfully", "STOPPED"));
    }

    @GetMapping("/attacks")
    public ResponseEntity<ApiResponse<Page<HoneypotAttackDto>>> getAttacks(
            @PageableDefault(size = 20, sort = "attackTime", direction = Sort.Direction.DESC) Pageable pageable) {
        return ResponseEntity.ok(ApiResponse.ok(honeypotService.getAttacks(pageable)));
    }

    @GetMapping("/attacks/recent")
    public ResponseEntity<ApiResponse<List<HoneypotAttackDto>>> getRecentAttacks() {
        return ResponseEntity.ok(ApiResponse.ok(honeypotService.getRecentAttacks()));
    }

    @GetMapping("/{id}/attacks")
    public ResponseEntity<ApiResponse<List<HoneypotAttackDto>>> getAttacksForHoneypot(@PathVariable UUID id) {
        return ResponseEntity.ok(ApiResponse.ok(honeypotService.getAttacksForHoneypot(id)));
    }

    @GetMapping("/stats")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getHoneypotStats() {
        return ResponseEntity.ok(ApiResponse.ok(honeypotService.getHoneypotStats()));
    }

    @PostMapping("/{id}/simulate-attack")
    public ResponseEntity<ApiResponse<HoneypotAttackDto>> simulateAttack(@PathVariable UUID id) {
        return ResponseEntity.ok(ApiResponse.ok("Attacker probe simulated", honeypotService.simulateAttackerProbe(id)));
    }
}