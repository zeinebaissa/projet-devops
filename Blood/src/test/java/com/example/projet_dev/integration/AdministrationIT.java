package com.example.projet_dev.integration;

import com.example.projet_dev.repository.*;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpMethod;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class AdministrationIT extends BaseIT {

    @Autowired PatientRepository patients;
    @Autowired DonRepository dons;
    @Autowired StockRepository stocks;
    @Autowired PredictionRepository predictions;
    @Autowired NotificationRepository notifications;
    @Autowired DemandeDeSangRepository demandes;
    @Autowired RendezVousRepository rendezVous;

    @BeforeEach
    void keycloakSimule() {
        when(keycloak.createAccount(any(), any(), any(), any())).thenAnswer(i -> "kc-" + i.getArgument(0));
    }

    private void lire(String... urls) throws Exception {
        for (String url : urls) {
            appel(admin, HttpMethod.GET, url, null).andExpect(status().isOk());
        }
    }

    private void creer(String url, String body) throws Exception {
        appel(admin, HttpMethod.POST, url, body).andExpect(status().isCreated());
    }

    private void modifier(HttpMethod m, String url, String body) throws Exception {
        appel(admin, m, url, body).andExpect(status().isOk());
    }

    private void supprimer(String url) throws Exception {
        appel(admin, HttpMethod.DELETE, url, null).andExpect(status().isNoContent());
    }

    @Test
    void crudDesComptes() throws Exception {
        for (String base : new String[]{"/api/admins", "/api/hopitaux", "/api/centres", "/api/donneurs"}) {
            String email = base.substring(5) + ".nouveau@test.tn";
            String body = "{\"nom\":\"N\",\"email\":\"" + email + "\",\"motDePasse\":\"pw\",\"ville\":\"Tunis\"}";
            creer(base, body);
            Long id = utilisateurs.findByEmailIgnoreCase(email).orElseThrow().getId();
            lire(base, base + "/" + id);
            modifier(HttpMethod.PUT, base + "/" + id, body);
            supprimer(base + "/" + id);
        }
        lire("/api/hopitaux?ville=Tunis", "/api/centres?ville=Tunis", "/api/donneurs?ville=Tunis",
                "/api/donneurs?groupeSanguin=O%2B", "/api/donneurs/disponibles",
                "/api/utilisateurs", "/api/utilisateurs/" + donneur.getId());
        supprimer("/api/utilisateurs/" + donneur.getId());
    }

    @Test
    void crudPatientsDonsStocksPredictions() throws Exception {
        String patient = "{\"nom\":\"Ali\",\"groupeSanguin\":\"O+\",\"hopital\":{\"id\":" + hopital.getId() + "}}";
        creer("/api/patients", patient);
        String p = "/api/patients/" + patients.findAll().get(0).getId();
        lire("/api/patients", p);
        modifier(HttpMethod.PUT, p, patient);
        supprimer(p);

        String don = "{\"dateDon\":\"2026-01-10\",\"quantite\":450}";
        creer("/api/dons", don);
        String d = "/api/dons/" + dons.findAll().get(0).getId();
        lire("/api/dons", d);
        modifier(HttpMethod.PUT, d, don);
        supprimer(d);

        String stock = "{\"groupeSanguin\":\"A+\",\"quantiteDisponible\":4,\"centreDeDon\":{\"id\":" + centre.getId() + "}}";
        creer("/api/stocks", stock);
        String s = "/api/stocks/" + stocks.findAll().get(0).getId();
        lire("/api/stocks", "/api/stocks?groupeSanguin=A%2B", s);
        modifier(HttpMethod.PUT, s, stock);
        supprimer(s);

        String prediction = "{\"mois\":10,\"annee\":2026,\"groupeSanguin\":\"O+\",\"quantitePrevue\":50,"
                + "\"centreDeDon\":{\"id\":" + centre.getId() + "}}";
        creer("/api/predictions", prediction);
        String pr = "/api/predictions/" + predictions.findAll().get(0).getId();
        lire("/api/predictions", "/api/predictions?groupeSanguin=O%2B", pr,
                "/api/centres/" + centre.getId() + "/predictions");
        modifier(HttpMethod.PUT, pr, prediction);
        supprimer(pr);
    }

    @Test
    void notificationsDemandesEtRendezVous() throws Exception {
        creer("/api/notifications/utilisateur/" + donneur.getId(), "{\"message\":\"Rappel\",\"type\":\"RAPPEL\"}");
        String n = "/api/notifications/" + notifications.findAll().get(0).getId();
        lire("/api/notifications", "/api/notifications?utilisateurId=" + donneur.getId(), n);
        modifier(HttpMethod.PATCH, n + "/lue", null);
        supprimer(n);

        creer("/api/hopitaux/" + hopital.getId() + "/demandes", "{\"groupeSanguin\":\"O+\",\"quantite\":1}");
        String d = "/api/demandes/" + demandes.findAll().get(0).getId();
        lire("/api/demandes", "/api/demandes?statut=EN_ATTENTE", d);
        modifier(HttpMethod.PUT, d, "{\"groupeSanguin\":\"O+\",\"quantite\":2,\"statut\":\"EN_ATTENTE\"}");
        modifier(HttpMethod.PATCH, d + "/statut", "{\"statut\":\"REFUSEE\"}");
        supprimer(d);

        creer("/api/donneurs/" + donneur.getId() + "/rendez-vous",
                "{\"date\":\"2099-01-01T09:00:00\",\"centreDeDon\":{\"id\":" + centre.getId() + "}}");
        String r = "/api/rendez-vous/" + rendezVous.findAll().get(0).getId();
        lire("/api/rendez-vous", "/api/rendez-vous?statut=PLANIFIE", r,
                "/api/rendez-vous/centre/" + centre.getId());
        modifier(HttpMethod.PUT, r, "{\"date\":\"2099-01-02T09:00:00\",\"statut\":\"CONFIRME\"}");
        modifier(HttpMethod.PATCH, r + "/statut", "{\"statut\":\"PLANIFIE\"}");
        creer(r + "/don", "{\"dateDon\":\"2026-01-10\",\"quantite\":450}");
        supprimer(r);
    }

    @Test
    void predictionDeDisponibiliteReserveeAuCentre() throws Exception {
        String url = "/api/ml/donneurs/" + donneur.getId() + "/disponibilite";
        appel(centre, HttpMethod.GET, url, null).andExpect(status().isOk());
        appel(admin, HttpMethod.GET, url, null).andExpect(status().isForbidden());
    }
}