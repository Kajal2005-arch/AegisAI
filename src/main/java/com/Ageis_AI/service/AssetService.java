package com.Ageis_AI.service;

import com.Ageis_AI.dto.request.AssetCreateRequest;
import com.Ageis_AI.dto.response.AssetDto;

import java.util.List;
import java.util.UUID;

public interface AssetService {
    AssetDto createAsset(AssetCreateRequest request);
    List<AssetDto> getAllAssets();
    AssetDto getAssetById(UUID id);
    void deleteAsset(UUID id);
}