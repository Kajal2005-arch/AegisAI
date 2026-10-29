package com.Ageis_AI.service;

import com.Ageis_AI.dto.request.HoneypotDeployRequest;
import com.Ageis_AI.dto.response.HoneypotAttackDto;
import com.Ageis_AI.dto.response.HoneypotDto;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.List;
import java.util.Map;
import java.util.UUID;

public interface HoneypotService {
    HoneypotDto deployHoneypot(HoneypotDeployRequest request);
    void stopHoneypot(UUID id);
    HoneypotAttackDto recordAttack(UUID honeypotId, String attackerIp, Integer attackerPort, String command, String payload);
    HoneypotAttackDto simulateAttackerProbe(UUID honeypotId);
    List<HoneypotDto> getAllHoneypots();
    HoneypotDto getHoneypotById(UUID id);
    Page<HoneypotAttackDto> getAttacks(Pageable pageable);
    List<HoneypotAttackDto> getRecentAttacks();
    List<HoneypotAttackDto> getAttacksForHoneypot(UUID honeypotId);
    Map<String, Object> getHoneypotStats();
}