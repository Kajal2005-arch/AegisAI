package com.Ageis_AI.repository;

import com.Ageis_AI.model.Honeypot;
import com.Ageis_AI.model.enums.HoneypotStatus;
import com.Ageis_AI.model.enums.HoneypotType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Repository
public interface HoneypotRepository extends JpaRepository<Honeypot, UUID> {
    List<Honeypot> findByStatus(HoneypotStatus status);
    Optional<Honeypot> findByType(HoneypotType type);
    long countByStatus(HoneypotStatus status);
}