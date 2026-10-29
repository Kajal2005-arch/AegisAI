package com.Ageis_AI.controller;

import com.Ageis_AI.dto.request.AssetCreateRequest;
import com.Ageis_AI.dto.response.ApiResponse;
import com.Ageis_AI.dto.response.AssetDto;
import com.Ageis_AI.service.AssetService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.UUID;

@RestController
@RequestMapping("/api/v1/assets")
@RequiredArgsConstructor
public class AssetController {

    private final AssetService assetService;

    @GetMapping
    public ResponseEntity<ApiResponse<List<AssetDto>>> getAllAssets() {
        return ResponseEntity.ok(ApiResponse.ok(assetService.getAllAssets()));
    }

    @GetMapping("/{id}")
    public ResponseEntity<ApiResponse<AssetDto>> getAssetById(@PathVariable UUID id) {
        return ResponseEntity.ok(ApiResponse.ok(assetService.getAssetById(id)));
    }

    @PostMapping
    public ResponseEntity<ApiResponse<AssetDto>> createAsset(@Valid @RequestBody AssetCreateRequest request) {
        return ResponseEntity.ok(ApiResponse.ok("Asset registered successfully", assetService.createAsset(request)));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<ApiResponse<String>> deleteAsset(@PathVariable UUID id) {
        assetService.deleteAsset(id);
        return ResponseEntity.ok(ApiResponse.ok("Asset deleted successfully", "DELETED"));
    }
}