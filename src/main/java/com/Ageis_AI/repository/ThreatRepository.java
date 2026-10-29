package com.Ageis_AI.repository;

import com.Ageis_AI.model.Threat;
import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.model.enums.ThreatType;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

@Repository
public interface ThreatRepository extends JpaRepository<Threat, UUID> {
    Page<Threat> findAllByOrderByDetectedAtDesc(Pageable pageable);
    List<Threat> findTop20ByOrderByDetectedAtDesc();
    long countBySeverity(Severity severity);
    long countByDetectedAtAfter(LocalDateTime timestamp);

    @Query("SELECT t.severity, COUNT(t) FROM Threat t GROUP BY t.severity")
    List<Object[]> countBySeverityGroup();

    @Query("SELECT t.threatType, COUNT(t) FROM Threat t GROUP BY t.threatType")
    List<Object[]> countByThreatTypeGroup();

    List<Threat> findBySourceIp(String sourceIp);
}