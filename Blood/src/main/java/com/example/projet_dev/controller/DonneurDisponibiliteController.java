package com.example.projet_dev.controller;



import com.example.projet_dev.DTO.DisponibiliteResponse;
import com.example.projet_dev.service.DonneurDisponibiliteService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/ml")
@RequiredArgsConstructor
@PreAuthorize("hasRole('CENTRE_DON')")
public class DonneurDisponibiliteController {

    private final DonneurDisponibiliteService service;

    @GetMapping("/donneurs/{donneurId}/disponibilite")
    public DisponibiliteResponse disponibilite(@PathVariable Long donneurId) {
        return service.predire(donneurId);
    }
}
