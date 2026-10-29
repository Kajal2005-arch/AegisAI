package com.Ageis_AI;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import java.security.SecureRandom;
import java.util.Base64;

@SpringBootTest
class ApplicationTests {

    @DynamicPropertySource
    static void dynamicJwtProperties(DynamicPropertyRegistry registry) {
        byte[] randomKey = new byte[32];
        new SecureRandom().nextBytes(randomKey);
        String ephemeralSecret = Base64.getEncoder().encodeToString(randomKey);
        registry.add("aegis.security.jwt.secret", () -> ephemeralSecret);
    }

    @Test
    void contextLoads() {
    }
}