package com.Ageis_AI.repository;

import com.Ageis_AI.model.Incident;
import com.Ageis_AI.model.enums.IncidentStatus;
import com.Ageis_AI.model.enums.Severity;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.UUID;

@Repository
public interface IncidentRepository extends JpaRepository<Incident, UUID> {
    Page<Incident> findAllByOrderByCreatedAtDesc(Pageable pageable);
    List<Incident> findTop20ByOrderByCreatedAtDesc();
    long countByStatus(IncidentStatus status);
    long countBySeverity(Severity severity);

    @Query("SELECT i.status, COUNT(i) FROM Incident i GROUP BY i.status")
    List<Object[]> countByStatusGroup();

    @Query("SELECT i.severity, COUNT(i) FROM Incident i GROUP BY i.severity")
    List<Object[]> countBySeverityGroup();
}