package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.request.AssetCreateRequest;
import com.Ageis_AI.dto.response.AssetDto;
import com.Ageis_AI.exception.ResourceNotFoundException;
import com.Ageis_AI.model.Asset;
import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.repository.AssetRepository;
import com.Ageis_AI.service.AssetService;
import jakarta.annotation.PostConstruct;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class AssetServiceImpl implements AssetService {

    private final AssetRepository assetRepository;

    @PostConstruct
    public void initDefaultAssets() {
        if (assetRepository.count() == 0) {
            assetRepository.save(Asset.builder().name("Core Database Server").ipAddress("192.168.1.10").hostname("db-primary.corp").os("Ubuntu Linux 22.04").assetType("Database").criticality(Severity.CRITICAL).build());
            assetRepository.save(Asset.builder().name("Primary Web Gateway").ipAddress("192.168.1.20").hostname("gw-web.corp").os("Red Hat Enterprise 9").assetType("Web Server").criticality(Severity.HIGH).build());
            assetRepository.save(Asset.builder().name("Internal Auth Node").ipAddress("192.168.1.30").hostname("auth-ldap.corp").os("Debian 12").assetType("Authentication").criticality(Severity.CRITICAL).build());
            assetRepository.save(Asset.builder().name("SOC Monitoring Workstation").ipAddress("192.168.1.100").hostname("soc-ws-01.corp").os("Windows 11 Enterprise").assetType("Workstation").criticality(Severity.MEDIUM).build());
        }
    }

    @Override
    @Transactional
    public AssetDto createAsset(AssetCreateRequest request) {
        Asset asset = Asset.builder()
                .name(request.getName())
                .ipAddress(request.getIpAddress())
                .hostname(request.getHostname())
                .os(request.getOs())
                .assetType(request.getAssetType())
                .criticality(request.getCriticality() != null ? request.getCriticality() : Severity.MEDIUM)
                .build();

        asset = assetRepository.save(asset);
        return mapToDto(asset);
    }

    @Override
    @Transactional(readOnly = true)
    public List<AssetDto> getAllAssets() {
        return assetRepository.findAll().stream().map(this::mapToDto).toList();
    }

    @Override
    @Transactional(readOnly = true)
    public AssetDto getAssetById(UUID id) {
        return assetRepository.findById(id).map(this::mapToDto)
                .orElseThrow(() -> new ResourceNotFoundException("Asset not found with ID: " + id));
    }

    @Override
    @Transactional
    public void deleteAsset(UUID id) {
        Asset asset = assetRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Asset not found with ID: " + id));
        assetRepository.delete(asset);
    }

    private AssetDto mapToDto(Asset entity) {
        return AssetDto.builder()
                .id(entity.getId())
                .name(entity.getName())
                .ipAddress(entity.getIpAddress())
                .hostname(entity.getHostname())
                .os(entity.getOs())
                .assetType(entity.getAssetType())
                .criticality(entity.getCriticality())
                .createdAt(entity.getCreatedAt())
                .build();
    }
}