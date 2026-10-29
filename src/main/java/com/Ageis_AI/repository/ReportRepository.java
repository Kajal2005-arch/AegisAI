package com.Ageis_AI.repository;

import com.Ageis_AI.model.Report;
import com.Ageis_AI.model.enums.ReportType;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.UUID;

@Repository
public interface ReportRepository extends JpaRepository<Report, UUID> {
    Page<Report> findAllByOrderByGeneratedAtDesc(Pageable pageable);
    List<Report> findByReportType(ReportType reportType);
}