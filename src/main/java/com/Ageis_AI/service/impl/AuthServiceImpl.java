package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.request.AuthRequest;
import com.Ageis_AI.dto.request.RegisterRequest;
import com.Ageis_AI.dto.response.AuthResponse;
import com.Ageis_AI.dto.response.UserDto;
import com.Ageis_AI.exception.BadRequestException;
import com.Ageis_AI.exception.ResourceNotFoundException;
import com.Ageis_AI.model.Role;
import com.Ageis_AI.model.User;
import com.Ageis_AI.model.enums.RoleType;
import com.Ageis_AI.repository.RoleRepository;
import com.Ageis_AI.repository.UserRepository;
import com.Ageis_AI.security.JwtTokenProvider;
import com.Ageis_AI.service.AuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class AuthServiceImpl implements AuthService {

    private final AuthenticationManager authenticationManager;
    private final UserRepository userRepository;
    private final RoleRepository roleRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtTokenProvider tokenProvider;

    @Override
    public AuthResponse login(AuthRequest request) {
        Authentication authentication = authenticationManager.authenticate(
                new UsernamePasswordAuthenticationToken(request.getUsername(), request.getPassword())
        );

        SecurityContextHolder.getContext().setAuthentication(authentication);
        String jwt = tokenProvider.generateToken(authentication);

        User user = userRepository.findByUsername(request.getUsername())
                .or(() -> userRepository.findByEmail(request.getUsername()))
                .orElseThrow(() -> new ResourceNotFoundException("User not found: " + request.getUsername()));

        List<String> roles = authentication.getAuthorities().stream()
                .map(GrantedAuthority::getAuthority)
                .collect(Collectors.toList());

        return AuthResponse.builder()
                .token(jwt)
                .type("Bearer")
                .id(user.getId())
                .username(user.getUsername())
                .email(user.getEmail())
                .roles(roles)
                .expiresIn(tokenProvider.getExpirationMs())
                .build();
    }

    @Override
    @Transactional
    public AuthResponse register(RegisterRequest request) {
        if (userRepository.existsByUsername(request.getUsername())) {
            throw new BadRequestException("Username is already taken: " + request.getUsername());
        }

        if (userRepository.existsByEmail(request.getEmail())) {
            throw new BadRequestException("Email is already in use: " + request.getEmail());
        }

        Set<Role> roles = new HashSet<>();
        if (request.getRoles() == null || request.getRoles().isEmpty()) {
            Role defaultRole = roleRepository.findByName(RoleType.ROLE_SECURITY_ANALYST)
                    .orElseGet(() -> roleRepository.save(Role.builder().name(RoleType.ROLE_SECURITY_ANALYST).build()));
            roles.add(defaultRole);
        } else {
            for (String roleName : request.getRoles()) {
                RoleType roleType;
                try {
                    roleType = RoleType.valueOf(roleName.startsWith("ROLE_") ? roleName : "ROLE_" + roleName);
                } catch (IllegalArgumentException e) {
                    roleType = RoleType.ROLE_SECURITY_ANALYST;
                }
                RoleType finalType = roleType;
                Role role = roleRepository.findByName(finalType)
                        .orElseGet(() -> roleRepository.save(Role.builder().name(finalType).build()));
                roles.add(role);
            }
        }

        User user = User.builder()
                .username(request.getUsername())
                .email(request.getEmail())
                .password(passwordEncoder.encode(request.getPassword()))
                .enabled(true)
                .roles(roles)
                .build();

        user = userRepository.save(user);

        String roleString = roles.stream().map(r -> r.getName().name()).collect(Collectors.joining(","));
        String token = tokenProvider.generateTokenFromUsername(user.getUsername(), roleString);

        return AuthResponse.builder()
                .token(token)
                .type("Bearer")
                .id(user.getId())
                .username(user.getUsername())
                .email(user.getEmail())
                .roles(roles.stream().map(r -> r.getName().name()).collect(Collectors.toList()))
                .expiresIn(tokenProvider.getExpirationMs())
                .build();
    }

    @Override
    @Transactional(readOnly = true)
    public UserDto getCurrentUser(String username) {
        User user = userRepository.findByUsername(username)
                .orElseThrow(() -> new ResourceNotFoundException("User not found: " + username));

        return UserDto.builder()
                .id(user.getId())
                .username(user.getUsername())
                .email(user.getEmail())
                .enabled(user.isEnabled())
                .roles(user.getRoles().stream().map(r -> r.getName().name()).collect(Collectors.toList()))
                .createdAt(user.getCreatedAt())
                .build();
    }
}