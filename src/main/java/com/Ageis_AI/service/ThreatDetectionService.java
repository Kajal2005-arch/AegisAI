package com.Ageis_AI.service;

import com.Ageis_AI.dto.response.HoneypotAttackDto;
import com.Ageis_AI.dto.response.NetworkEventDto;
import com.Ageis_AI.dto.response.ThreatDto;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.List;
import java.util.Map;
import java.util.UUID;

public interface ThreatDetectionService {
    void analyzeNetworkEvent(NetworkEventDto event);
    void analyzeHoneypotAttack(HoneypotAttackDto attack);
    ThreatDto createThreat(ThreatDto threatDto);
    Page<ThreatDto> getThreats(Pageable pageable);
    List<ThreatDto> getRecentThreats();
    ThreatDto getThreatById(UUID id);
    Map<String, Object> getThreatAnalytics();
    Map<String, Object> analyzeIp(String ipAddress);
}