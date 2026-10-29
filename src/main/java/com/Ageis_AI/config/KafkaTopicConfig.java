package com.Ageis_AI.config;

import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;

@Configuration
@ConditionalOnProperty(name = "aegis.kafka.enabled", havingValue = "true", matchIfMissing = false)
public class KafkaTopicConfig {

    @Value("${aegis.kafka.topics.network-events:network-events}")
    private String networkEventsTopic;

    @Value("${aegis.kafka.topics.security-events:security-events}")
    private String securityEventsTopic;

    @Value("${aegis.kafka.topics.threat-alerts:threat-alerts}")
    private String threatAlertsTopic;

    @Value("${aegis.kafka.topics.incident-events:incident-events}")
    private String incidentEventsTopic;

    @Value("${aegis.kafka.topics.honeypot-events:honeypot-events}")
    private String honeypotEventsTopic;

    @Bean
    public NewTopic networkEventsTopic() {
        return TopicBuilder.name(networkEventsTopic).partitions(3).replicas(1).build();
    }

    @Bean
    public NewTopic securityEventsTopic() {
        return TopicBuilder.name(securityEventsTopic).partitions(3).replicas(1).build();
    }

    @Bean
    public NewTopic threatAlertsTopic() {
        return TopicBuilder.name(threatAlertsTopic).partitions(3).replicas(1).build();
    }

    @Bean
    public NewTopic incidentEventsTopic() {
        return TopicBuilder.name(incidentEventsTopic).partitions(3).replicas(1).build();
    }

    @Bean
    public NewTopic honeypotEventsTopic() {
        return TopicBuilder.name(honeypotEventsTopic).partitions(3).replicas(1).build();
    }
}