package com.example.projet_dev.DTO;

import com.fasterxml.jackson.annotation.JsonProperty;

public record DisponibiliteResponse(
        @JsonProperty("accept_percent") double acceptPercent,
        @JsonProperty("refuse_percent") double refusePercent
) {}
