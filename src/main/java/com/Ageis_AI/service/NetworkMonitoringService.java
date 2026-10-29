package com.Ageis_AI.service;

import com.Ageis_AI.dto.response.NetworkEventDto;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.List;
import java.util.Map;

public interface NetworkMonitoringService {
    void startCapture();
    void stopCapture();
    boolean isCapturing();
    Map<String, Object> getStatus();
    NetworkEventDto processPacket(String srcIp, String dstIp, Integer srcPort, Integer dstPort, String protocol, int size, String flags);
    Page<NetworkEventDto> getRecentEvents(Pageable pageable);
    List<NetworkEventDto> getRecentEvents();
    void triggerSimulationBurst(int count, boolean includeAttack);
}