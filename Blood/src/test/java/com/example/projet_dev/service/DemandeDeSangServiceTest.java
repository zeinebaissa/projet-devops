package com.example.projet_dev.service;

import com.example.projet_dev.entity.DemandeDeSang;
import com.example.projet_dev.entity.Hopital;
import com.example.projet_dev.entity.Stock;
import com.example.projet_dev.repository.DemandeDeSangRepository;
import com.example.projet_dev.repository.StockRepository;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.HttpStatus;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

import static com.example.projet_dev.service.Fixtures.assertStatus;
import static com.example.projet_dev.service.Fixtures.centre;
import static com.example.projet_dev.service.Fixtures.stock;
import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class DemandeDeSangServiceTest {

    @Mock DemandeDeSangRepository repository;
    @Mock HopitalService hopitalService;
    @Mock CentreDeDonService centreService;
    @Mock StockRepository stockRepository;
    @Mock NotificationService notificationService;
    @InjectMocks DemandeDeSangService service;

    private DemandeDeSang demande() {
        Hopital h = new Hopital();
        h.setId(5L);
        DemandeDeSang d = new DemandeDeSang();
        d.setId(1L);
        d.setStatut("EN_ATTENTE");
        d.setGroupeSanguin("O+");
        d.setQuantite(3);
        d.setHopital(h);
        d.setDateCreation(LocalDateTime.now().minusHours(2));
        when(repository.findById(1L)).thenReturn(Optional.of(d));
        return d;
    }

    @Test
    void accepterRetireLesPochesDuStock() {
        demande();
        Stock s = stock("O+", 10);
        when(centreService.findById(2L)).thenReturn(centre(2L));
        when(stockRepository.findByCentreDeDonId(2L)).thenReturn(List.of(s));
        when(repository.save(any(DemandeDeSang.class))).thenAnswer(i -> i.getArgument(0));

        DemandeDeSang r = service.repondre(2L, 1L, "ACCEPTEE", null);

        assertThat(s.getQuantiteDisponible()).isEqualTo(7);
        assertThat(r.getUnitesFournies()).isEqualTo(3);
        verify(notificationService).envoyer(eq(5L), any());
    }

    @Test
    void refuser() {
        demande();
        when(centreService.findById(2L)).thenReturn(centre(2L));
        when(repository.save(any(DemandeDeSang.class))).thenAnswer(i -> i.getArgument(0));

        assertThat(service.repondre(2L, 1L, "REFUSEE", null).getUnitesFournies()).isZero();
    }

    @Test
    void stockInsuffisant() {
        demande();
        when(centreService.findById(2L)).thenReturn(centre(2L));
        when(stockRepository.findByCentreDeDonId(2L)).thenReturn(List.of());

        assertStatus(HttpStatus.CONFLICT, () -> service.repondre(2L, 1L, "ACCEPTEE", 1));
    }

    @Test
    void quantiteOuStatutInvalide() {
        demande();
        when(centreService.findById(2L)).thenReturn(centre(2L));

        assertStatus(HttpStatus.BAD_REQUEST, () -> service.repondre(2L, 1L, "ACCEPTEE", 4));
        assertStatus(HttpStatus.BAD_REQUEST, () -> service.repondre(2L, 1L, "AUTRE", 1));
    }

    @Test
    void demandeDejaTraiteeOuPriseParUnAutreCentre() {
        DemandeDeSang d = demande();
        d.setCentreDeDon(centre(3L));
        assertStatus(HttpStatus.FORBIDDEN, () -> service.repondre(2L, 1L, "REFUSEE", null));
        d.setStatut("ACCEPTEE");
        assertStatus(HttpStatus.CONFLICT, () -> service.repondre(2L, 1L, "REFUSEE", null));
    }

    @Test
    void envoyerImposeLesChampsServeur() {
        DemandeDeSang data = new DemandeDeSang();
        data.setStatut("ACCEPTEE");
        data.setUnitesFournies(99);
        when(repository.save(data)).thenReturn(data);

        DemandeDeSang r = service.envoyer(5L, data);

        assertThat(r.getStatut()).isEqualTo("EN_ATTENTE");
        assertThat(r.getUnitesFournies()).isZero();
    }
}