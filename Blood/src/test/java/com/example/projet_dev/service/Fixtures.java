package com.example.projet_dev.service;

import com.example.projet_dev.entity.CentreDeDon;
import com.example.projet_dev.entity.Donneur;
import com.example.projet_dev.entity.Stock;
import org.assertj.core.api.ThrowableAssert.ThrowingCallable;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDate;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

final class Fixtures {

    private Fixtures() {
    }

    static void assertStatus(HttpStatus status, ThrowingCallable call) {
        assertThatThrownBy(call).isInstanceOfSatisfying(ResponseStatusException.class,
                e -> assertThat(e.getStatusCode()).isEqualTo(status));
    }

    static Donneur donneurEligible(Long id) {
        Donneur d = new Donneur();
        d.setId(id);
        d.setNom("Amine");
        d.setEmail("amine@test.tn");
        d.setSexe("M");
        d.setDateNaissance(LocalDate.now().minusYears(30));
        d.setPoids(70f);
        d.setHemoglobine(14f);
        d.setGroupeSanguin("O+");
        return d;
    }

    static CentreDeDon centre(Long id) {
        CentreDeDon c = new CentreDeDon();
        c.setId(id);
        c.setNom("Centre Manouba");
        c.setEmail("centre@test.tn");
        return c;
    }

    static Stock stock(String groupe, int quantite) {
        Stock s = new Stock();
        s.setGroupeSanguin(groupe);
        s.setQuantiteDisponible(quantite);
        return s;
    }
}