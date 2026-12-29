package com.example.projet_dev.service;


import com.example.projet_dev.DTO.DisponibiliteResponse;
import com.example.projet_dev.DTO.MlFeatures;
import com.example.projet_dev.entity.Donneur;
import com.example.projet_dev.repository.DonneurRepository;
import com.example.projet_dev.repository.RendezVousRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class DonneurDisponibiliteService {

    // ⚠️ À ADAPTER aux valeurs réelles du champ RendezVous.statut dans ta base
    private static final Set<String> STATUTS_HONORES = Set.of("TERMINE");
    private static final Set<String> STATUTS_MANQUES = Set.of("ABSENT", "ANNULE");

    private final RestClient mlRestClient;
    private final DonneurRepository donneurRepository;
    private final RendezVousRepository rendezVousRepository;

    @Transactional(readOnly = true)
    public DisponibiliteResponse predire(Long donneurId) {
        Donneur donneur = donneurRepository.findById(donneurId)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND, "Donneur introuvable"));

        MlFeatures features = buildFeatures(donneur);

        try {
            return mlRestClient.post()
                    .uri("/predict")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(features)
                    .retrieve()
                    .body(DisponibiliteResponse.class);
        } catch (RestClientException e) {
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE,
                    "Service de prédiction indisponible", e);
        }
    }

    private MlFeatures buildFeatures(Donneur d) {
        LocalDate today = LocalDate.now();
        LocalDateTime now = LocalDateTime.now();

        // 1. jours depuis le dernier don (null si jamais donné)
        Double days = d.getDernierDon() == null ? null
                : (double) Math.max(0, ChronoUnit.DAYS.between(d.getDernierDon(), today));

        // 2. nombre total de dons
        int total = d.getTotalDons() == null ? 0 : Math.max(0, d.getTotalDons());

        // 3. mois depuis le premier don (approximé par le plus ancien RDV honoré)
        LocalDateTime premier = rendezVousRepository.premiereDate(d.getId(), STATUTS_HONORES);
        Double months = premier == null ? null
                : (double) Math.max(0, ChronoUnit.MONTHS.between(premier.toLocalDate(), today));

        // 4. taux de présence = RDV honorés / RDV passés (honorés + manqués)
        long honores = rendezVousRepository.countPasses(d.getId(), now, STATUTS_HONORES);
        long manques = rendezVousRepository.countPasses(d.getId(), now, STATUTS_MANQUES);
        long passes = honores + manques;
        Double showRate = passes < 3 ? null : (double) honores / passes;

        return new MlFeatures(days, total, months, showRate);
    }
}