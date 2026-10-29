package com.Ageis_AI.websocket;

import com.Ageis_AI.dto.response.*;
import lombok.RequiredArgsConstructor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class WebSocketEventPublisher {

    private static final Logger logger = LoggerFactory.getLogger(WebSocketEventPublisher.class);
    private final SimpMessagingTemplate messagingTemplate;

    public void publishThreatAlert(ThreatDto threat) {
        try {
            messagingTemplate.convertAndSend("/topic/threats", threat);
            messagingTemplate.convertAndSend("/topic/alerts", threat);
            logger.info("Published real-time threat alert: {} ({})", threat.getThreatType(), threat.getSeverity());
        } catch (Exception e) {
            logger.warn("Failed to publish threat alert to WebSocket: {}", e.getMessage());
        }
    }

    public void publishIncidentEvent(IncidentDto incident) {
        try {
            messagingTemplate.convertAndSend("/topic/incidents", incident);
            messagingTemplate.convertAndSend("/topic/alerts", incident);
            logger.info("Published real-time incident update: {} [{}]", incident.getTitle(), incident.getStatus());
        } catch (Exception e) {
            logger.warn("Failed to publish incident update to WebSocket: {}", e.getMessage());
        }
    }

    public void publishHoneypotAttack(HoneypotAttackDto attack) {
        try {
            messagingTemplate.convertAndSend("/topic/honeypot", attack);
            messagingTemplate.convertAndSend("/topic/alerts", attack);
            logger.info("Published honeypot attack event from IP: {}", attack.getAttackerIp());
        } catch (Exception e) {
            logger.warn("Failed to publish honeypot attack to WebSocket: {}", e.getMessage());
        }
    }

    public void publishNetworkEvent(NetworkEventDto event) {
        try {
            messagingTemplate.convertAndSend("/topic/network", event);
        } catch (Exception e) {
            logger.warn("Failed to publish network event to WebSocket: {}", e.getMessage());
        }
    }

    public void publishDashboardUpdate(DashboardOverviewDto overview) {
        try {
            messagingTemplate.convertAndSend("/topic/dashboard", overview);
        } catch (Exception e) {
            logger.warn("Failed to publish dashboard update to WebSocket: {}", e.getMessage());
        }
    }
}