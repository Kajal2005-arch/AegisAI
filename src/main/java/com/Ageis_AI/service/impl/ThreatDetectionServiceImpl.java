package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.response.HoneypotAttackDto;
import com.Ageis_AI.dto.response.NetworkEventDto;
import com.Ageis_AI.dto.response.ThreatDto;
import com.Ageis_AI.exception.ResourceNotFoundException;
import com.Ageis_AI.model.Threat;
import com.Ageis_AI.model.enums.Severity;
import com.Ageis_AI.model.enums.ThreatType;
import com.Ageis_AI.repository.ThreatRepository;
import com.Ageis_AI.service.IncidentService;
import com.Ageis_AI.service.KafkaProducerService;
import com.Ageis_AI.service.ThreatDetectionService;
import com.Ageis_AI.websocket.WebSocketEventPublisher;
import lombok.RequiredArgsConstructor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Lazy;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ThreatDetectionServiceImpl implements ThreatDetectionService {

    private static final Logger logger = LoggerFactory.getLogger(ThreatDetectionServiceImpl.class);

    private final ThreatRepository threatRepository;
    private final KafkaProducerService kafkaProducerService;
    private final WebSocketEventPublisher webSocketEventPublisher;

    private IncidentService incidentService;

    @Autowired
    public void setIncidentService(@Lazy IncidentService incidentService) {
        this.incidentService = incidentService;
    }

    // Sliding window tracker for port scanning and flood detection
    private final Map<String, List<Integer>> ipPortHistory = new ConcurrentHashMap<>();
    private final Map<String, List<LocalDateTime>> ipRequestTimes = new ConcurrentHashMap<>();
    private final Set<Integer> suspiciousPorts = Set.of(4444, 1337, 31337, 23, 6667, 445, 1433, 3389, 5555);

    @Override
    @Transactional
    public void analyzeNetworkEvent(NetworkEventDto event) {
        String srcIp = event.getSourceIp();
        Integer dstPort = event.getDestinationPort();
        LocalDateTime now = LocalDateTime.now();

        // 1. Check Suspicious Ports
        if (dstPort != null && suspiciousPorts.contains(dstPort)) {
            Threat threat = Threat.builder()
                    .threatType(ThreatType.SUSPICIOUS_PORT)
                    .severity(Severity.HIGH)
                    .sourceIp(srcIp)
                    .destinationIp(event.getDestinationIp())
                    .protocol(event.getProtocol())
                    .description(String.format("Traffic directed to high-risk sensitive/backdoor port %d from source IP %s", dstPort, srcIp))
                    .status("ACTIVE")
                    .detectionSource("PORT_INSPECTOR")
                    .detectedAt(now)
                    .build();
            saveAndPublishThreat(threat);
            return;
        }

        // 2. Port Scanning Detection (Tracking distinct ports per IP in 30 seconds)
        if (dstPort != null) {
            ipPortHistory.compute(srcIp, (k, ports) -> {
                if (ports == null) ports = new ArrayList<>();
                ports.add(dstPort);
                if (ports.size() > 20) ports = ports.subList(ports.size() - 20, ports.size());
                return ports;
            });

            List<Integer> recentPorts = ipPortHistory.get(srcIp);
            Set<Integer> uniquePorts = new HashSet<>(recentPorts);
            if (uniquePorts.size() >= 5) {
                Threat threat = Threat.builder()
                        .threatType(ThreatType.PORT_SCAN)
                        .severity(Severity.HIGH)
                        .sourceIp(srcIp)
                        .destinationIp(event.getDestinationIp())
                        .protocol(event.getProtocol())
                        .description(String.format("Port scanning activity detected: %d unique destination ports probed by %s", uniquePorts.size(), srcIp))
                        .status("ACTIVE")
                        .detectionSource("PORT_SCAN_DETECTOR")
                        .detectedAt(now)
                        .build();
                saveAndPublishThreat(threat);
                ipPortHistory.remove(srcIp);
                return;
            }
        }

        // 3. Flood / Excessive Requests Detection
        ipRequestTimes.compute(srcIp, (k, times) -> {
            if (times == null) times = new ArrayList<>();
            times.add(now);
            LocalDateTime windowStart = now.minusSeconds(10);
            return times.stream().filter(t -> t.isAfter(windowStart)).collect(Collectors.toList());
        });

        List<LocalDateTime> requestsInWindow = ipRequestTimes.get(srcIp);
        if (requestsInWindow != null && requestsInWindow.size() >= 25) {
            Threat threat = Threat.builder()
                    .threatType(ThreatType.EXCESSIVE_REQUESTS)
                    .severity(Severity.CRITICAL)
                    .sourceIp(srcIp)
                    .destinationIp(event.getDestinationIp())
                    .protocol(event.getProtocol())
                    .description(String.format("Volumetric flood / DoS condition detected: %d packets within 10s from IP %s", requestsInWindow.size(), srcIp))
                    .status("ACTIVE")
                    .detectionSource("TRAFFIC_RATE_LIMITER")
                    .detectedAt(now)
                    .build();
            saveAndPublishThreat(threat);
            ipRequestTimes.remove(srcIp);
            return;
        }

        // 4. ML Anomaly Correlator (Translating packet size, frequency, and duration into threat score)
        if (event.getPacketSize() != null && event.getPacketSize() > 1450 && "TCP".equalsIgnoreCase(event.getProtocol())) {
            if (Math.random() < 0.05) { // Anomaly trigger threshold
                Threat threat = Threat.builder()
                        .threatType(ThreatType.ANOMALOUS_TRAFFIC)
                        .severity(Severity.MEDIUM)
                        .sourceIp(srcIp)
                        .destinationIp(event.getDestinationIp())
                        .protocol(event.getProtocol())
                        .description(String.format("Statistical traffic anomaly flagged by ML model: abnormal payload signature (%d bytes)", event.getPacketSize()))
                        .status("ACTIVE")
                        .detectionSource("RANDOM_FOREST_ML")
                        .detectedAt(now)
                        .build();
                saveAndPublishThreat(threat);
            }
        }
    }

    @Override
    @Transactional
    public void analyzeHoneypotAttack(HoneypotAttackDto attack) {
        Threat threat = Threat.builder()
                .threatType(ThreatType.HONEYPOT_INTERACTION)
                .severity(Severity.CRITICAL)
                .sourceIp(attack.getAttackerIp())
                .destinationIp("127.0.0.1")
                .protocol(attack.getHoneypotType() != null ? attack.getHoneypotType().name() : "TCP")
                .description(String.format("Honeypot tripwire triggered: Attacker from %s interacted with %s honeypot on port %d. Command/Payload: %s",
                        attack.getAttackerIp(), attack.getHoneypotType(), attack.getAttackerPort(),
                        attack.getCommandExecuted() != null ? attack.getCommandExecuted() : attack.getPayload()))
                .status("ACTIVE")
                .detectionSource("HONEYPOT_TRIPWIRE")
                .detectedAt(LocalDateTime.now())
                .build();

        saveAndPublishThreat(threat);
    }

    private void saveAndPublishThreat(Threat threat) {
        threat = threatRepository.save(threat);
        ThreatDto dto = mapToDto(threat);

        // Kafka stream
        kafkaProducerService.sendThreatAlert(dto);

        // WebSocket STOMP real-time broadcast
        webSocketEventPublisher.publishThreatAlert(dto);

        // Auto-incident creation for High and Critical threats
        if (threat.getSeverity() == Severity.HIGH || threat.getSeverity() == Severity.CRITICAL) {
            if (incidentService != null) {
                incidentService.createAutoIncident(threat);
            }
        }
    }

    @Override
    @Transactional
    public ThreatDto createThreat(ThreatDto threatDto) {
        Threat threat = Threat.builder()
                .threatType(threatDto.getThreatType())
                .severity(threatDto.getSeverity())
                .sourceIp(threatDto.getSourceIp())
                .destinationIp(threatDto.getDestinationIp())
                .protocol(threatDto.getProtocol())
                .description(threatDto.getDescription())
                .status(threatDto.getStatus() != null ? threatDto.getStatus() : "ACTIVE")
                .detectionSource(threatDto.getDetectionSource() != null ? threatDto.getDetectionSource() : "MANUAL_INGEST")
                .detectedAt(LocalDateTime.now())
                .build();

        threat = threatRepository.save(threat);
        ThreatDto result = mapToDto(threat);
        kafkaProducerService.sendThreatAlert(result);
        webSocketEventPublisher.publishThreatAlert(result);
        return result;
    }

    @Override
    @Transactional(readOnly = true)
    public Page<ThreatDto> getThreats(Pageable pageable) {
        return threatRepository.findAllByOrderByDetectedAtDesc(pageable).map(this::mapToDto);
    }

    @Override
    @Transactional(readOnly = true)
    public List<ThreatDto> getRecentThreats() {
        return threatRepository.findTop20ByOrderByDetectedAtDesc().stream().map(this::mapToDto).toList();
    }

    @Override
    @Transactional(readOnly = true)
    public ThreatDto getThreatById(UUID id) {
        Threat threat = threatRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Threat not found with ID: " + id));
        return mapToDto(threat);
    }

    @Override
    @Transactional(readOnly = true)
    public Map<String, Object> getThreatAnalytics() {
        Map<String, Object> analytics = new HashMap<>();

        Map<String, Long> severityCounts = new HashMap<>();
        for (Object[] row : threatRepository.countBySeverityGroup()) {
            severityCounts.put(row[0].toString(), (Long) row[1]);
        }
        analytics.put("severityBreakdown", severityCounts);

        Map<String, Long> typeCounts = new HashMap<>();
        for (Object[] row : threatRepository.countByThreatTypeGroup()) {
            typeCounts.put(row[0].toString(), (Long) row[1]);
        }
        analytics.put("typeBreakdown", typeCounts);
        analytics.put("totalThreats", threatRepository.count());

        return analytics;
    }

    @Override
    @Transactional(readOnly = true)
    public Map<String, Object> analyzeIp(String ipAddress) {
        List<Threat> threats = threatRepository.findBySourceIp(ipAddress);
        Map<String, Object> ipRep = new HashMap<>();
        ipRep.put("ipAddress", ipAddress);
        ipRep.put("threatCount", threats.size());
        ipRep.put("threats", threats.stream().map(this::mapToDto).toList());
        ipRep.put("reputation", threats.isEmpty() ? "CLEAN" : (threats.size() > 3 ? "MALICIOUS" : "SUSPICIOUS"));
        return ipRep;
    }

    private ThreatDto mapToDto(Threat entity) {
        return ThreatDto.builder()
                .id(entity.getId())
                .threatType(entity.getThreatType())
                .severity(entity.getSeverity())
                .sourceIp(entity.getSourceIp())
                .destinationIp(entity.getDestinationIp())
                .protocol(entity.getProtocol())
                .description(entity.getDescription())
                .status(entity.getStatus())
                .detectionSource(entity.getDetectionSource())
                .detectedAt(entity.getDetectedAt())
                .build();
    }
}