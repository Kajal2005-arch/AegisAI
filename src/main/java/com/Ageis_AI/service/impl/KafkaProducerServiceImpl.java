package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.response.HoneypotAttackDto;
import com.Ageis_AI.dto.response.IncidentDto;
import com.Ageis_AI.dto.response.NetworkEventDto;
import com.Ageis_AI.dto.response.ThreatDto;
import com.Ageis_AI.service.KafkaProducerService;
import lombok.RequiredArgsConstructor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class KafkaProducerServiceImpl implements KafkaProducerService {

    private static final Logger logger = LoggerFactory.getLogger(KafkaProducerServiceImpl.class);

    @Autowired(required = false)
    private KafkaTemplate<String, Object> kafkaTemplate;

    @Value("${aegis.kafka.topics.network-events:network-events}")
    private String networkEventsTopic;

    @Value("${aegis.kafka.topics.threat-alerts:threat-alerts}")
    private String threatAlertsTopic;

    @Value("${aegis.kafka.topics.incident-events:incident-events}")
    private String incidentEventsTopic;

    @Value("${aegis.kafka.topics.honeypot-events:honeypot-events}")
    private String honeypotEventsTopic;

    @Override
    public void sendNetworkEvent(NetworkEventDto event) {
        if (kafkaTemplate != null) {
            try {
                kafkaTemplate.send(networkEventsTopic, event.getSourceIp(), event);
                logger.debug("Sent network event to Kafka: {} -> {}", event.getSourceIp(), event.getDestinationIp());
            } catch (Exception e) {
                logger.debug("Kafka stream unavailable for network event: {}", e.getMessage());
            }
        }
    }

    @Override
    public void sendThreatAlert(ThreatDto threat) {
        if (kafkaTemplate != null) {
            try {
                kafkaTemplate.send(threatAlertsTopic, threat.getId().toString(), threat);
                logger.info("Sent threat alert to Kafka: {} ({})", threat.getThreatType(), threat.getSeverity());
            } catch (Exception e) {
                logger.debug("Kafka stream unavailable for threat alert: {}", e.getMessage());
            }
        }
    }

    @Override
    public void sendIncidentEvent(IncidentDto incident) {
        if (kafkaTemplate != null) {
            try {
                kafkaTemplate.send(incidentEventsTopic, incident.getId().toString(), incident);
                logger.info("Sent incident event to Kafka: {}", incident.getTitle());
            } catch (Exception e) {
                logger.debug("Kafka stream unavailable for incident: {}", e.getMessage());
            }
        }
    }

    @Override
    public void sendHoneypotEvent(HoneypotAttackDto attack) {
        if (kafkaTemplate != null) {
            try {
                kafkaTemplate.send(honeypotEventsTopic, attack.getAttackerIp(), attack);
                logger.info("Sent honeypot attack event to Kafka: {}", attack.getAttackerIp());
            } catch (Exception e) {
                logger.debug("Kafka stream unavailable for honeypot attack: {}", e.getMessage());
            }
        }
    }
}