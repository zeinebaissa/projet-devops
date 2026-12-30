package com.example.projet_dev.service;

import com.example.projet_dev.entity.CentreDeDon;
import com.example.projet_dev.entity.Stock;
import com.example.projet_dev.repository.StockRepository;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.HttpStatus;

import java.util.List;
import java.util.Optional;

import static com.example.projet_dev.service.Fixtures.assertStatus;
import static com.example.projet_dev.service.Fixtures.centre;
import static com.example.projet_dev.service.Fixtures.stock;
import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class StockServiceTest {

    @Mock StockRepository repository;
    @Mock CentreDeDonService centreService;
    @InjectMocks StockService service;

    @Test
    void groupeInvalideOuQuantiteNegative() {
        assertStatus(HttpStatus.BAD_REQUEST, () -> service.definirQuantite(1L, "Z+", 1));
        assertStatus(HttpStatus.BAD_REQUEST, () -> service.definirQuantite(1L, "O+", -1));
    }

    @Test
    void capaciteDepassee() {
        CentreDeDon c = centre(1L);
        c.setCapaciteStock(10);
        when(centreService.findById(1L)).thenReturn(c);
        when(repository.findByCentreDeDonId(1L)).thenReturn(List.of(stock("A+", 8)));

        assertStatus(HttpStatus.CONFLICT, () -> service.definirQuantite(1L, "O+", 3));
    }

    @Test
    void creeLaLigneDeStockSiAbsente() {
        when(centreService.findById(1L)).thenReturn(centre(1L));
        when(repository.findByCentreDeDonId(1L)).thenReturn(List.of());
        when(repository.save(any(Stock.class))).thenAnswer(i -> i.getArgument(0));

        Stock s = service.definirQuantite(1L, "O-", 5);

        assertThat(s.getGroupeSanguin()).isEqualTo("O-");
        assertThat(s.getQuantiteDisponible()).isEqualTo(5);
    }

    @Test
    void creationMiseAJourSuppression() {
        Stock existant = stock("A+", 1);
        when(repository.findById(1L)).thenReturn(Optional.of(existant));
        when(repository.save(any(Stock.class))).thenAnswer(i -> i.getArgument(0));
        when(centreService.findById(2L)).thenReturn(centre(2L));
        Stock data = stock("B+", 4);
        data.setCentreDeDon(centre(2L));

        assertThat(service.create(stock("A+", 2)).getCentreDeDon()).isNull();
        assertThat(service.update(1L, data).getQuantiteDisponible()).isEqualTo(4);
        service.delete(1L);
    }

    @Test
    void stockInconnu() {
        when(repository.findById(9L)).thenReturn(Optional.empty());
        assertStatus(HttpStatus.NOT_FOUND, () -> service.findById(9L));
    }
}