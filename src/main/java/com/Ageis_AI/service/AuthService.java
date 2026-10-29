package com.Ageis_AI.service;

import com.Ageis_AI.dto.request.AuthRequest;
import com.Ageis_AI.dto.request.RegisterRequest;
import com.Ageis_AI.dto.response.AuthResponse;
import com.Ageis_AI.dto.response.UserDto;

public interface AuthService {
    AuthResponse login(AuthRequest request);
    AuthResponse register(RegisterRequest request);
    UserDto getCurrentUser(String username);
}