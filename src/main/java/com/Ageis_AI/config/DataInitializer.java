package com.Ageis_AI.config;

import com.Ageis_AI.model.Role;
import com.Ageis_AI.model.enums.RoleType;
import com.Ageis_AI.repository.RoleRepository;
import lombok.RequiredArgsConstructor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Configuration;

@Configuration
@RequiredArgsConstructor
public class DataInitializer implements CommandLineRunner {

    private static final Logger logger = LoggerFactory.getLogger(DataInitializer.class);

    private final RoleRepository roleRepository;

    @Override
    public void run(String... args) {
        // Initialize Default Roles in Database without hardcoding any user credentials
        roleRepository.findByName(RoleType.ROLE_ADMIN)
                .orElseGet(() -> roleRepository.save(Role.builder().name(RoleType.ROLE_ADMIN).build()));

        roleRepository.findByName(RoleType.ROLE_SECURITY_ANALYST)
                .orElseGet(() -> roleRepository.save(Role.builder().name(RoleType.ROLE_SECURITY_ANALYST).build()));

        roleRepository.findByName(RoleType.ROLE_VIEWER)
                .orElseGet(() -> roleRepository.save(Role.builder().name(RoleType.ROLE_VIEWER).build()));

        logger.info("AegisAI Security Roles initialized (ROLE_ADMIN, ROLE_SECURITY_ANALYST, ROLE_VIEWER).");
    }
}