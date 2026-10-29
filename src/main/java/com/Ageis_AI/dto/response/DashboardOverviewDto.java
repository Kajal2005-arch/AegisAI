package com.Ageis_AI.dto.response;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class DashboardOverviewDto {
    // KPI metrics
    private long activeThreats;
    private long criticalThreats;
    private long openIncidents;
    private long resolvedIncidents;
    private long totalVulnerabilities;
    private long activeHoneypots;
    private long totalHoneypotAttacks;
    private long uniqueAttackerIps;
    private long packetsCaptured24h;

    // Charts & breakdowns
    private Map<String, Long> threatSeverityBreakdown;
    private Map<String, Long> incidentStatusBreakdown;
    private Map<String, Long> protocolDistribution;
    private Map<String, Long> vulnerabilitySeverityBreakdown;
    private Map<String, Long> honeypotAttacksByType;

    // Recent items for live tables
    private List<ThreatDto> recentThreats;
    private List<IncidentDto> recentIncidents;
    private List<HoneypotAttackDto> recentHoneypotAttacks;
    private List<NetworkEventDto> recentNetworkEvents;
}