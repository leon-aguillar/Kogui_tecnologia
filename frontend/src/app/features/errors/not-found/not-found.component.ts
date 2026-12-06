import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { EmptyStateComponent } from '../../../shared/empty-state/empty-state.component';

@Component({
  selector: 'kg-not-found',
  imports: [RouterLink, EmptyStateComponent],
  template: `
    <kg-empty-state icon="bi-question-circle" title="Página não encontrada"
                    text="O endereço acessado não existe ou foi movido.">
      <a class="kg-btn kg-btn-secondary" routerLink="/">Voltar ao catálogo</a>
    </kg-empty-state>
  `,
})
export class NotFoundComponent {}
