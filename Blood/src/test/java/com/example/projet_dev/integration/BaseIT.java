package com.example.projet_dev.integration;

import com.example.projet_dev.entity.*;
import com.example.projet_dev.repository.UtilisateurRepository;
import com.example.projet_dev.service.DonneurDisponibiliteService;
import com.example.projet_dev.service.KeycloakIdentityService;
import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.request;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
@Transactional
abstract class BaseIT {

    @Autowired MockMvc mvc;
    @Autowired UtilisateurRepository utilisateurs;

    @MockitoBean KeycloakIdentityService keycloak;
    @MockitoBean DonneurDisponibiliteService disponibilite;

    Admin admin;
    Hopital hopital;
    CentreDeDon centre;
    Donneur donneur;

    @BeforeEach
    void comptes() {
        admin = enregistrer(new Admin(), "admin");
        hopital = enregistrer(new Hopital(), "hopital");
        centre = enregistrer(new CentreDeDon(), "centre");
        Donneur d = new Donneur();
        d.setSexe("M");
        d.setDateNaissance(LocalDate.now().minusYears(30));
        d.setPoids(70f);
        d.setHemoglobine(14f);
        d.setGroupeSanguin("O+");
        d.setDisponibilite(true);
        donneur = enregistrer(d, "donneur");
    }

    private <T extends Utilisateur> T enregistrer(T u, String nom) {
        u.setNom(nom);
        u.setEmail(nom + "@test.tn");
        u.setKeycloakId("kc-" + nom);
        return utilisateurs.save(u);
    }

    ResultActions appel(Utilisateur u, HttpMethod method, String url, String body) throws Exception {
        MockHttpServletRequestBuilder req = request(method, url).with(jwt()
                .jwt(j -> j.subject(u.getKeycloakId()).claim("email", u.getEmail()))
                .authorities(new SimpleGrantedAuthority("ROLE_" + u.getRole())));
        if (body != null) req.contentType(MediaType.APPLICATION_JSON).content(body);
        return mvc.perform(req);
    }
}