import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { EmptyStateComponent } from '../../../shared/empty-state/empty-state.component';

@Component({
  selector: 'kg-forbidden',
  imports: [RouterLink, EmptyStateComponent],
  template: `
    <kg-empty-state icon="bi-exclamation-triangle" title="Acesso negado"
                    text="Você não tem permissão para acessar esta página.">
      <a class="kg-btn kg-btn-secondary" routerLink="/">Voltar ao catálogo</a>
    </kg-empty-state>
  `,
})
export class ForbiddenComponent {}
