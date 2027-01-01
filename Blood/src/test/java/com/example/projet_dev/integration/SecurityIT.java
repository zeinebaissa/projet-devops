package com.example.projet_dev.integration;

import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class SecurityIT extends BaseIT {

    @Test
    void sansTokenRefuse() throws Exception {
        mvc.perform(get("/api/me")).andExpect(status().isUnauthorized());
    }

    @Test
    void donneurInterditSurLAdministration() throws Exception {
        appel(donneur, HttpMethod.GET, "/api/stocks", null).andExpect(status().isForbidden());
    }

    @Test
    void unDonneurNeVoitPasLeProfilDUnAutre() throws Exception {
        appel(donneur, HttpMethod.GET, "/api/donneurs/" + centre.getId() + "/eligibilite", null)
                .andExpect(status().isForbidden());
    }

    @Test
    void profilDeLUtilisateurConnecte() throws Exception {
        appel(donneur, HttpMethod.GET, "/api/me", null)
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.role").value("DONNEUR"))
                .andExpect(jsonPath("$.motDePasse").doesNotExist());
    }
}