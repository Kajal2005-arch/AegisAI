package com.Ageis_AI.service;

import com.Ageis_AI.dto.response.DashboardOverviewDto;

public interface DashboardService {
    DashboardOverviewDto getOverview();
    void broadcastDashboardUpdate();
}