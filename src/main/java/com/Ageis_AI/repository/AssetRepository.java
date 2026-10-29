package com.Ageis_AI.repository;

import com.Ageis_AI.model.Asset;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;
import java.util.UUID;

@Repository
public interface AssetRepository extends JpaRepository<Asset, UUID> {
    Optional<Asset> findByIpAddress(String ipAddress);
    Optional<Asset> findByName(String name);
}