package com.example.projet_dev.repository;

import com.example.projet_dev.entity.RendezVous;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.LocalDateTime;
import java.util.Collection;
import java.util.List;

public interface RendezVousRepository extends JpaRepository<RendezVous, Long> {
    List<RendezVous> findByDonneurId(Long donneurId);
    List<RendezVous> findByCentreDeDonId(Long centreDeDonId);
    List<RendezVous> findByStatut(String statut);
    @Query("""
           select count(r) from RendezVous r
           where r.donneur.id = :donneurId
             and r.date < :now
             and r.statut in :statuts
           """)
    long countPasses(@Param("donneurId") Long donneurId,
                     @Param("now") LocalDateTime now,
                     @Param("statuts") Collection<String> statuts);

    @Query("""
           select min(r.date) from RendezVous r
           where r.donneur.id = :donneurId
             and r.statut in :statuts
           """)
    LocalDateTime premiereDate(@Param("donneurId") Long donneurId,
                               @Param("statuts") Collection<String> statuts);
}