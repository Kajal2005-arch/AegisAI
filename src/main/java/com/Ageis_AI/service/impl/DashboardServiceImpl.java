package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.response.DashboardOverviewDto;
import com.Ageis_AI.model.enums.HoneypotStatus;
import com.Ageis_AI.model.enums.IncidentStatus;
import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.repository.*;
import com.Ageis_AI.service.DashboardService;
import com.Ageis_AI.service.HoneypotService;
import com.Ageis_AI.service.IncidentService;
import com.Ageis_AI.service.NetworkMonitoringService;
import com.Ageis_AI.service.ThreatDetectionService;
import com.Ageis_AI.websocket.WebSocketEventPublisher;
import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class DashboardServiceImpl implements DashboardService {

    private final ThreatRepository threatRepository;
    private final IncidentRepository incidentRepository;
    private final VulnerabilityRepository vulnerabilityRepository;
    private final HoneypotRepository honeypotRepository;
    private final HoneypotAttackRepository honeypotAttackRepository;
    private final NetworkEventRepository networkEventRepository;

    private final ThreatDetectionService threatDetectionService;
    private final IncidentService incidentService;
    private final HoneypotService honeypotService;
    private final NetworkMonitoringService networkMonitoringService;
    private final WebSocketEventPublisher webSocketEventPublisher;

    @Override
    @Transactional(readOnly = true)
    public DashboardOverviewDto getOverview() {
        LocalDateTime twentyFourHoursAgo = LocalDateTime.now().minusHours(24);

        // Breakdowns
        Map<String, Long> threatSeverity = new HashMap<>();
        for (Object[] row : threatRepository.countBySeverityGroup()) {
            threatSeverity.put(row[0].toString(), (Long) row[1]);
        }

        Map<String, Long> incidentStatus = new HashMap<>();
        for (Object[] row : incidentRepository.countByStatusGroup()) {
            incidentStatus.put(row[0].toString(), (Long) row[1]);
        }

        Map<String, Long> protocols = new HashMap<>();
        for (Object[] row : networkEventRepository.countByProtocol()) {
            protocols.put(row[0] != null ? row[0].toString() : "UNKNOWN", (Long) row[1]);
        }

        Map<String, Long> vulnSeverity = new HashMap<>();
        for (Object[] row : vulnerabilityRepository.countBySeverityGroup()) {
            vulnSeverity.put(row[0].toString(), (Long) row[1]);
        }

        Map<String, Long> hpAttacks = new HashMap<>();
        for (Object[] row : honeypotAttackRepository.countAttacksByHoneypotType()) {
            hpAttacks.put(row[0].toString(), (Long) row[1]);
        }

        return DashboardOverviewDto.builder()
                .activeThreats(threatRepository.count())
                .criticalThreats(threatRepository.countBySeverity(Severity.CRITICAL))
                .openIncidents(incidentRepository.countByStatus(IncidentStatus.OPEN) + incidentRepository.countByStatus(IncidentStatus.INVESTIGATING))
                .resolvedIncidents(incidentRepository.countByStatus(IncidentStatus.RESOLVED) + incidentRepository.countByStatus(IncidentStatus.CLOSED))
                .totalVulnerabilities(vulnerabilityRepository.count())
                .activeHoneypots(honeypotRepository.countByStatus(HoneypotStatus.ACTIVE) + honeypotRepository.countByStatus(HoneypotStatus.ATTACKED))
                .totalHoneypotAttacks(honeypotAttackRepository.count())
                .uniqueAttackerIps(honeypotAttackRepository.countDistinctAttackerIps())
                .packetsCaptured24h(networkEventRepository.countByCapturedAtAfter(twentyFourHoursAgo))
                .threatSeverityBreakdown(threatSeverity)
                .incidentStatusBreakdown(incidentStatus)
                .protocolDistribution(protocols)
                .vulnerabilitySeverityBreakdown(vulnSeverity)
                .honeypotAttacksByType(hpAttacks)
                .recentThreats(threatDetectionService.getRecentThreats())
                .recentIncidents(incidentService.getRecentIncidents())
                .recentHoneypotAttacks(honeypotService.getRecentAttacks())
                .recentNetworkEvents(networkMonitoringService.getRecentEvents())
                .build();
    }

    @Override
    public void broadcastDashboardUpdate() {
        DashboardOverviewDto overview = getOverview();
        webSocketEventPublisher.publishDashboardUpdate(overview);
    }

    @Scheduled(fixedRate = 10000)
    public void scheduledDashboardPush() {
        broadcastDashboardUpdate();
    }
}