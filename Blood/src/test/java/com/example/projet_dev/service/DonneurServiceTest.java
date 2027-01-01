package com.example.projet_dev.service;

import com.example.projet_dev.entity.Don;
import com.example.projet_dev.entity.Donneur;
import com.example.projet_dev.entity.RendezVous;
import com.example.projet_dev.repository.DonneurRepository;
import com.example.projet_dev.repository.UtilisateurRepository;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.HttpStatus;

import java.time.LocalDate;
import java.util.Optional;

import static com.example.projet_dev.service.Fixtures.assertStatus;
import static com.example.projet_dev.service.Fixtures.donneurEligible;
import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class DonneurServiceTest {

    @Mock DonneurRepository repository;
    @Mock UtilisateurRepository utilisateurRepository;
    @Mock KeycloakIdentityService keycloak;
    @InjectMocks DonneurService service;

    private String raison(Donneur d) {
        when(repository.findById(1L)).thenReturn(Optional.of(d));
        return service.raisonNonEligible(1L);
    }

    @Test
    void donneurEligible_aucuneRaison() {
        when(repository.findById(1L)).thenReturn(Optional.of(donneurEligible(1L)));
        assertThat(service.verifierEligibilite(1L)).isTrue();
    }

    @Test
    void profilIncomplet() {
        Donneur d = donneurEligible(1L);
        d.setPoids(null);
        assertThat(raison(d)).startsWith("Profil incomplet");
    }

    @Test
    void mineurRefuse() {
        Donneur d = donneurEligible(1L);
        d.setDateNaissance(LocalDate.now().minusYears(17));
        assertThat(raison(d)).contains("18 et 65");
    }

    @Test
    void poidsInsuffisant() {
        Donneur d = donneurEligible(1L);
        d.setPoids(49f);
        assertThat(raison(d)).contains("50 kg");
    }

    @Test
    void hemoglobineInsuffisante() {
        Donneur d = donneurEligible(1L);
        d.setSexe("F");
        d.setHemoglobine(11f);
        assertThat(raison(d)).contains("12 g/dL");
    }

    @Test
    void dernierDonTropRecent() {
        Donneur d = donneurEligible(1L);
        d.setDernierDon(LocalDate.now().minusDays(30));
        assertThat(raison(d)).startsWith("Dernier don trop récent");
    }

    @Test
    void donneurInconnu() {
        when(repository.findById(9L)).thenReturn(Optional.empty());
        assertStatus(HttpStatus.NOT_FOUND, () -> service.findById(9L));
    }

    @Test
    void creationAvecEmailExistant() {
        when(utilisateurRepository.existsByEmail("amine@test.tn")).thenReturn(true);
        assertStatus(HttpStatus.CONFLICT, () -> service.create(donneurEligible(null)));
    }

    @Test
    void creationInitialiseLesValeursParDefaut() {
        Donneur d = donneurEligible(null);
        when(keycloak.createAccount(any(), any(), any(), any())).thenReturn("kc-1");
        when(repository.save(d)).thenReturn(d);

        Donneur saved = service.create(d);

        assertThat(saved.getKeycloakId()).isEqualTo("kc-1");
        assertThat(saved.getTotalDons()).isZero();
        assertThat(saved.getDisponibilite()).isTrue();
    }

    @Test
    void miseAJourEtSuppression() {
        Donneur d = donneurEligible(1L);
        when(repository.findById(1L)).thenReturn(Optional.of(d));
        when(repository.save(d)).thenReturn(d);
        Donneur data = donneurEligible(null);
        data.setNom("Sami");
        data.setDisponibilite(false);

        assertThat(service.update(1L, data).getNom()).isEqualTo("Sami");
        assertThat(service.updateProfil(1L, data).getDisponibilite()).isFalse();
        service.delete(1L);
        verify(repository).delete(d);
    }

    @Test
    void historiqueIgnoreLesRendezVousSansDon() {
        Donneur d = donneurEligible(1L);
        RendezVous avecDon = new RendezVous();
        avecDon.setDon(new Don());
        d.getRendezVous().add(avecDon);
        d.getRendezVous().add(new RendezVous());
        when(repository.findById(1L)).thenReturn(Optional.of(d));

        assertThat(service.consulterHistorique(1L)).hasSize(1);
    }
}