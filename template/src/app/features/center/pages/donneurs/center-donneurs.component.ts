import { Component, inject } from '@angular/core';
import { DatePipe, DecimalPipe, NgIf } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { CenterStore } from '../../center.store';
import { CenterService } from '../../center.service';
import { Donneur } from '../../../../shared/models/backend.model';
import { GROUPES_SANGUINS } from '../../../../shared/constants/blood-groups';

interface PredictionState {
  loading: boolean;
  error?: string;
  accept?: number;
  refuse?: number;
}

@Component({
  standalone: true,
  imports: [FormsModule, DatePipe, DecimalPipe, NgIf, RouterLink],
  templateUrl: './center-donneurs.component.html',
  styles: [`
    /* Étend uniquement cette page vers la droite, dans la marge vide */
    :host {
      display: block;
      margin-right: calc(-1 * max(0px, (100vw - 1180px) / 2 - 30px));
    }

    /* Tableau compact : pas de scroll horizontal */
    .table-wrap { overflow-x: visible; }
    table { width: 100%; }
    th, td { padding: 8px 6px; font-size: 0.85rem; }
    th { white-space: nowrap; }
    td:nth-child(4) { white-space: nowrap; }

    /* Boutons en ligne et compacts */
    .actions {
      display: flex;
      flex-direction: row;
      flex-wrap: nowrap;
      align-items: center;
      gap: 4px;
    }
    .actions .btn {
      white-space: nowrap;
      padding: 4px 8px;
      font-size: 0.78rem;
    }

    .prediction {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      align-items: center;
      margin-top: 0.4rem;
      font-size: 0.8rem;
      font-weight: 600;
    }
    .pred-yes { color: #15803d; }
    .pred-no { color: #b91c1c; }
    .pred-error { color: #b91c1c; font-weight: 400; }
    .pred-note { color: #6b7280; font-weight: 400; }
  `]
})
export class CenterDonneursComponent {
  readonly groupes = GROUPES_SANGUINS;

  private service = inject(CenterService);

  filtre = { texte: '', groupe: '', disponibles: false };

  predictions: Record<number, PredictionState> = {};

  constructor(public store: CenterStore) {}

  get donneurs(): Donneur[] {
    const t = this.filtre.texte.trim().toLowerCase();
    return this.store.donneurs.filter(d =>
      (!t || d.nom.toLowerCase().includes(t) || d.email.toLowerCase().includes(t) || (d.ville ?? '').toLowerCase().includes(t)) &&
      (!this.filtre.groupe || d.groupeSanguin === this.filtre.groupe) &&
      (!this.filtre.disponibles || d.disponibilite));
  }

  predict(d: Donneur): void {
  // Donneur indisponible : pas d'appel à l'API
  if (!d.disponibilite) {
    this.predictions[d.id] = { loading: false, error: 'Donneur indisponible' };
    return;
  }

  this.predictions[d.id] = { loading: true };

  this.service.predireDisponibilite(d.id).subscribe({
    next: (r) => {
      this.predictions[d.id] = {
        loading: false,
        accept: r.accept_percent,
        refuse: r.refuse_percent,
      };
    },
    error: () => {
      this.predictions[d.id] = {
        loading: false,
        error: 'Prédiction indisponible',
      };
    },
  });
}
}