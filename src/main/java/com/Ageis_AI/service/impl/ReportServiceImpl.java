package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.request.ReportGenerateRequest;
import com.Ageis_AI.dto.response.ReportDto;
import com.Ageis_AI.exception.ResourceNotFoundException;
import com.Ageis_AI.model.Report;
import com.Ageis_AI.model.User;
import com.Ageis_AI.model.enums.ReportType;
import com.Ageis_AI.repository.*;
import com.Ageis_AI.service.ReportService;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class ReportServiceImpl implements ReportService {

    private final ReportRepository reportRepository;
    private final UserRepository userRepository;
    private final ThreatRepository threatRepository;
    private final IncidentRepository incidentRepository;
    private final VulnerabilityRepository vulnerabilityRepository;
    private final HoneypotAttackRepository honeypotAttackRepository;
    private final NetworkEventRepository networkEventRepository;
    private final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    @Transactional
    public ReportDto generateReport(ReportGenerateRequest request, String username) {
        User user = null;
        if (username != null) {
            user = userRepository.findByUsername(username).orElse(null);
        }

        String title = request.getTitle() != null ? request.getTitle()
                : "AegisAI Security Report - " + request.getReportType() + " (" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm")) + ")";

        Map<String, Object> data = new HashMap<>();
        data.put("generatedAt", LocalDateTime.now().toString());
        data.put("reportType", request.getReportType());
        data.put("totalThreats", threatRepository.count());
        data.put("totalIncidents", incidentRepository.count());
        data.put("totalVulnerabilities", vulnerabilityRepository.count());
        data.put("totalHoneypotAttacks", honeypotAttackRepository.count());
        data.put("totalNetworkPackets", networkEventRepository.count());

        String summary = String.format("Executive Security Report for %s. Evaluated %d network packets, %d threats, and %d active incidents across monitored infrastructure.",
                request.getReportType(), networkEventRepository.count(), threatRepository.count(), incidentRepository.count());

        String contentJson;
        try {
            contentJson = objectMapper.writeValueAsString(data);
        } catch (Exception e) {
            contentJson = "{}";
        }

        String paramsJson;
        try {
            paramsJson = objectMapper.writeValueAsString(request);
        } catch (Exception e) {
            paramsJson = "{}";
        }

        Report report = Report.builder()
                .title(title)
                .reportType(request.getReportType())
                .summary(summary)
                .parametersJson(paramsJson)
                .contentData(contentJson)
                .generatedBy(user)
                .generatedAt(LocalDateTime.now())
                .build();

        report = reportRepository.save(report);
        return mapToDto(report);
    }

    @Override
    @Transactional(readOnly = true)
    public Page<ReportDto> getReports(Pageable pageable) {
        return reportRepository.findAllByOrderByGeneratedAtDesc(pageable).map(this::mapToDto);
    }

    @Override
    @Transactional(readOnly = true)
    public ReportDto getReportById(UUID id) {
        return reportRepository.findById(id).map(this::mapToDto)
                .orElseThrow(() -> new ResourceNotFoundException("Report not found with ID: " + id));
    }

    @Override
    @Transactional(readOnly = true)
    public String exportReportContent(UUID id) {
        Report report = reportRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Report not found with ID: " + id));
        return report.getContentData();
    }

    private ReportDto mapToDto(Report entity) {
        return ReportDto.builder()
                .id(entity.getId())
                .title(entity.getTitle())
                .reportType(entity.getReportType())
                .summary(entity.getSummary())
                .parametersJson(entity.getParametersJson())
                .contentData(entity.getContentData())
                .generatedByName(entity.getGeneratedBy() != null ? entity.getGeneratedBy().getUsername() : "System")
                .generatedAt(entity.getGeneratedAt())
                .build();
    }
}