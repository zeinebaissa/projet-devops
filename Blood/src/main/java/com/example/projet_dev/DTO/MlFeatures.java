package com.example.projet_dev.DTO;


import com.fasterxml.jackson.annotation.JsonProperty;

public record MlFeatures(
        @JsonProperty("days_since_last_donation") Double daysSinceLastDonation,
        @JsonProperty("total_donations") int totalDonations,
        @JsonProperty("months_since_first_donation") Double monthsSinceFirstDonation,
        @JsonProperty("show_rate") Double showRate
) {}
