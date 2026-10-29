package com.Ageis_AI.service;

import com.Ageis_AI.dto.response.HoneypotAttackDto;
import com.Ageis_AI.dto.response.IncidentDto;
import com.Ageis_AI.dto.response.NetworkEventDto;
import com.Ageis_AI.dto.response.ThreatDto;

public interface KafkaProducerService {
    void sendNetworkEvent(NetworkEventDto event);
    void sendThreatAlert(ThreatDto threat);
    void sendIncidentEvent(IncidentDto incident);
    void sendHoneypotEvent(HoneypotAttackDto attack);
}