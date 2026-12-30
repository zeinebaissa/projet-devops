package com.example.projet_dev.integration;

import com.example.projet_dev.repository.*;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpMethod;

import java.time.LocalDateTime;

import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class ParcoursMetierIT extends BaseIT {

    @Autowired DemandeDeSangRepository demandes;
    @Autowired RendezVousRepository rendezVous;
    @Autowired CreneauRepository creneaux;
    @Autowired AppelDonRepository appels;

    private static String date(int jours) {
        return LocalDateTime.now().plusDays(jours).withNano(0).toString();
    }

    @Test
    void demandeDeSangDeLHopitalAuCentre() throws Exception {
        String c = "/api/centres/" + centre.getId();
        String h = "/api/hopitaux/" + hopital.getId();

        appel(hopital, HttpMethod.POST, h + "/demandes", "{\"groupeSanguin\":\"O+\",\"quantite\":2}")
                .andExpect(status().isCreated()).andExpect(jsonPath("$.statut").value("EN_ATTENTE"));
        Long id = demandes.findAll().get(0).getId();

        appel(centre, HttpMethod.PUT, c + "/stocks", "{\"groupeSanguin\":\"O+\",\"quantiteDisponible\":5}")
                .andExpect(status().isOk());
        appel(centre, HttpMethod.GET, c + "/demandes", null).andExpect(status().isOk());
        appel(centre, HttpMethod.PATCH, c + "/demandes/" + id, "{\"statut\":\"ACCEPTEE\"}")
                .andExpect(status().isOk()).andExpect(jsonPath("$.unitesFournies").value(2));
        appel(centre, HttpMethod.GET, c + "/stocks", null)
                .andExpect(jsonPath("$[0].quantiteDisponible").value(3));
        appel(hopital, HttpMethod.GET, h + "/demandes", null).andExpect(status().isOk());
        appel(hopital, HttpMethod.GET, h + "/patients", null).andExpect(status().isOk());
        appel(hopital, HttpMethod.GET, h, null).andExpect(status().isOk());
    }

    @Test
    void rendezVousPuisDon() throws Exception {
        String d = "/api/donneurs/" + donneur.getId();
        String c = "/api/centres/" + centre.getId();

        appel(donneur, HttpMethod.GET, d + "/eligibilite", null).andExpect(jsonPath("$.eligible").value(true));
        appel(donneur, HttpMethod.PUT, d + "/profil",
                "{\"sexe\":\"M\",\"dateNaissance\":\"1995-01-01\",\"poids\":72,\"hemoglobine\":14,\"groupeSanguin\":\"O+\"}")
                .andExpect(status().isOk());
        appel(donneur, HttpMethod.POST, d + "/rendez-vous",
                "{\"date\":\"" + date(5) + "\",\"centreDeDon\":{\"id\":" + centre.getId() + "}}")
                .andExpect(status().isCreated());
        Long id = rendezVous.findAll().get(0).getId();

        appel(centre, HttpMethod.PATCH, c + "/rendez-vous/" + id, "{\"statut\":\"CONFIRME\"}")
                .andExpect(status().isOk());
        appel(centre, HttpMethod.POST, c + "/rendez-vous/" + id + "/don", "{\"quantite\":450}")
                .andExpect(status().isCreated()).andExpect(jsonPath("$.statut").value("TERMINE"));
        appel(centre, HttpMethod.GET, c + "/rendez-vous", null).andExpect(status().isOk());
        appel(donneur, HttpMethod.GET, d + "/rendez-vous", null).andExpect(status().isOk());
        appel(centre, HttpMethod.GET, d + "/historique", null).andExpect(status().isOk());
    }

    @Test
    void appelAuxDonneurs() throws Exception {
        String c = "/api/centres/" + centre.getId();
        String d = "/api/donneurs/" + donneur.getId();

        appel(centre, HttpMethod.POST, c + "/creneaux", "{\"date\":\"" + date(7) + "\",\"capacite\":2}")
                .andExpect(status().isCreated());
        appel(centre, HttpMethod.GET, c + "/creneaux", null).andExpect(status().isOk());
        appel(centre, HttpMethod.POST, c + "/appels", "{\"groupeSanguin\":\"O+\"}")
                .andExpect(status().isCreated()).andExpect(jsonPath("$.donneursAppeles").value(1));
        Long appelId = appels.findAll().get(0).getId();
        Long creneauId = creneaux.findAll().get(0).getId();

        appel(centre, HttpMethod.GET, c + "/appels", null).andExpect(status().isOk());
        appel(donneur, HttpMethod.GET, d + "/appels", null).andExpect(status().isOk());
        appel(donneur, HttpMethod.GET, d + "/appels/" + appelId + "/creneaux", null).andExpect(status().isOk());
        appel(donneur, HttpMethod.POST, d + "/appels/" + appelId + "/accepter", "{\"creneauId\":" + creneauId + "}")
                .andExpect(status().isCreated());
        appel(donneur, HttpMethod.POST, d + "/appels/" + appelId + "/refuser", null)
                .andExpect(status().isConflict());
        appel(centre, HttpMethod.DELETE, c + "/creneaux/" + creneauId, null).andExpect(status().isConflict());

        Long rdvId = rendezVous.findAll().get(0).getId();
        appel(donneur, HttpMethod.PATCH, d + "/rendez-vous/" + rdvId + "/annuler", null)
                .andExpect(status().isOk());
        appel(centre, HttpMethod.DELETE, c + "/creneaux/" + creneauId, null).andExpect(status().isNoContent());
        appel(centre, HttpMethod.POST, c + "/rendez-vous",
                "{\"donneurEmail\":\"donneur@test.tn\",\"date\":\"" + date(9) + "\"}")
                .andExpect(status().isCreated());
    }
}